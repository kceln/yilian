"""内容管理后台接口（需要管理员认证）。

所有接口都通过 ``require_admin``（HTTP Basic Auth）校验，普通学员无法访问。
登录接口返回当前管理员信息（认证成功即返回；后续管理接口仍各自校验）。
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.response import ApiResponse
from app.db.session import get_db
from app.models.admin import AdminUser
from app.models.practice import ExamType
from app.models.vocabulary import (
    ContentReviewStatus,
    VocabularyDifficulty,
    VocabularyItemType,
    VocabularyTopic,
)
from app.schemas.admin import (
    AdminAuditLogOut,
    AdminBatchPreviewOut,
    AdminBatchPublishIn,
    AdminItemEditIn,
    AdminLoginOut,
    AdminReviewActionIn,
    AdminSourceOut,
    AdminVocabularyDetail,
    AdminVocabularyListItem,
    AdminVocabularyStats,
)
from app.schemas.common import PageData
from app.services import vocabulary_admin_service as service
from app.services.admin_service import require_admin

router = APIRouter(prefix="/admin", tags=["内容管理后台"])

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


@router.get("/me", response_model=ApiResponse[AdminLoginOut], summary="当前管理员信息")
def get_me(
    admin: AdminUser = Depends(require_admin),
) -> ApiResponse[AdminLoginOut]:
    return ApiResponse.ok(AdminLoginOut(username=admin.username, role=admin.role.value))


@router.get(
    "/vocabulary/stats",
    response_model=ApiResponse[AdminVocabularyStats],
    summary="词汇统计",
)
def get_stats(
    admin: AdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[AdminVocabularyStats]:
    return ApiResponse.ok(service.build_stats(db))


@router.get(
    "/vocabulary",
    response_model=ApiResponse[PageData[AdminVocabularyListItem]],
    summary="词汇管理列表",
)
def list_vocabulary(
    admin: AdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
    keyword: Annotated[str | None, Query(max_length=50)] = None,
    item_type: Annotated[VocabularyItemType | None, Query()] = None,
    topic: Annotated[VocabularyTopic | None, Query()] = None,
    exam_type: Annotated[ExamType | None, Query()] = None,
    review_status: Annotated[ContentReviewStatus | None, Query()] = None,
    published_state: Annotated[str | None, Query()] = None,
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=MAX_PAGE_SIZE)] = DEFAULT_PAGE_SIZE,
) -> ApiResponse[PageData[AdminVocabularyListItem]]:
    if published_state not in (None, "published", "unpublished", "never"):
        raise HTTPException(status_code=422, detail="published_state 取值非法")
    items, total = service.list_items(
        db,
        keyword=keyword,
        item_type=item_type,
        topic=topic,
        exam_type=exam_type,
        review_status=review_status,
        published_state=published_state,
        page=page,
        page_size=page_size,
    )
    pages = (total + page_size - 1) // page_size if total else 0
    return ApiResponse.ok(
        PageData[AdminVocabularyListItem](
            items=items, total=total, page=page, page_size=page_size, pages=pages
        )
    )


@router.get(
    "/vocabulary/{item_id}",
    response_model=ApiResponse[AdminVocabularyDetail],
    summary="词汇详情（管理侧，含全部状态）",
)
def get_vocabulary(
    item_id: int,
    admin: AdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[AdminVocabularyDetail]:
    item = service.get_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="词条不存在")
    return ApiResponse.ok(service.build_detail(db, item))


@router.put(
    "/vocabulary/{item_id}",
    response_model=ApiResponse[AdminVocabularyDetail],
    summary="编辑词条",
)
def edit_vocabulary(
    item_id: int,
    body: AdminItemEditIn,
    admin: AdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[AdminVocabularyDetail]:
    item = service.get_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="词条不存在")
    service.edit_item(
        db,
        item=item,
        admin_username=admin.username,
        headword=body.headword,
        phonetic_br=body.phonetic_br,
        phonetic_us=body.phonetic_us,
        phrase_type=body.phrase_type,
        difficulty=body.difficulty,
        senses=[s.model_dump() for s in body.senses] if body.senses is not None else None,
        examples=[e.model_dump() for e in body.examples] if body.examples is not None else None,
        topics=body.topics,
        exam_types=body.exam_types,
        note=body.note,
    )
    db.commit()
    return ApiResponse.ok(service.build_detail(db, service.get_item(db, item_id)))


@router.post(
    "/vocabulary/{item_id}/approve",
    response_model=ApiResponse[AdminVocabularyDetail],
    summary="通过审核（暂不发布）",
)
def approve_vocabulary(
    item_id: int,
    body: AdminReviewActionIn | None = None,
    admin: AdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[AdminVocabularyDetail]:
    item = service.get_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="词条不存在")
    service.approve_item(db, item=item, admin_username=admin.username, note=body.note if body else None)
    db.commit()
    return ApiResponse.ok(service.build_detail(db, service.get_item(db, item_id)))


@router.post(
    "/vocabulary/{item_id}/publish",
    response_model=ApiResponse[AdminVocabularyDetail],
    summary="通过并发布",
)
def publish_vocabulary(
    item_id: int,
    body: AdminReviewActionIn | None = None,
    admin: AdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[AdminVocabularyDetail]:
    item = service.get_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="词条不存在")
    service.publish_item(db, item=item, admin_username=admin.username, note=body.note if body else None)
    db.commit()
    return ApiResponse.ok(service.build_detail(db, service.get_item(db, item_id)))


@router.post(
    "/vocabulary/{item_id}/reject",
    response_model=ApiResponse[AdminVocabularyDetail],
    summary="退回修改 / 标记不合格",
)
def reject_vocabulary(
    item_id: int,
    body: AdminReviewActionIn | None = None,
    admin: AdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[AdminVocabularyDetail]:
    item = service.get_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="词条不存在")
    service.reject_item(db, item=item, admin_username=admin.username, note=body.note if body else None)
    db.commit()
    return ApiResponse.ok(service.build_detail(db, service.get_item(db, item_id)))


@router.post(
    "/vocabulary/{item_id}/unpublish",
    response_model=ApiResponse[AdminVocabularyDetail],
    summary="下架",
)
def unpublish_vocabulary(
    item_id: int,
    body: AdminReviewActionIn | None = None,
    admin: AdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[AdminVocabularyDetail]:
    item = service.get_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="词条不存在")
    service.unpublish_item(db, item=item, admin_username=admin.username, note=body.note if body else None)
    db.commit()
    return ApiResponse.ok(service.build_detail(db, service.get_item(db, item_id)))


@router.post(
    "/vocabulary/{item_id}/mark-review",
    response_model=ApiResponse[AdminVocabularyDetail],
    summary="标记待复核",
)
def mark_review_vocabulary(
    item_id: int,
    body: AdminReviewActionIn | None = None,
    admin: AdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[AdminVocabularyDetail]:
    item = service.get_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="词条不存在")
    service.mark_review_item(db, item=item, admin_username=admin.username, note=body.note if body else None)
    db.commit()
    return ApiResponse.ok(service.build_detail(db, service.get_item(db, item_id)))


@router.get(
    "/vocabulary-batch/preview",
    response_model=ApiResponse[AdminBatchPreviewOut],
    summary="批量发布预览（不落库）",
)
def batch_publish_preview(
    admin: AdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
    item_type: Annotated[VocabularyItemType | None, Query()] = None,
    topic: Annotated[VocabularyTopic | None, Query()] = None,
    exam_type: Annotated[ExamType | None, Query()] = None,
    review_status: Annotated[ContentReviewStatus | None, Query()] = None,
) -> ApiResponse[AdminBatchPreviewOut]:
    result = service.batch_publish_preview(
        db,
        item_type=item_type,
        topic=topic,
        exam_type=exam_type,
        review_status=review_status,
    )
    return ApiResponse.ok(AdminBatchPreviewOut(**result))


@router.post(
    "/vocabulary-batch/publish",
    response_model=ApiResponse[dict],
    summary="批量发布（须先预览确认）",
)
def batch_publish(
    body: AdminBatchPublishIn,
    admin: AdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[dict]:
    count = service.batch_publish(db, ids=body.ids, admin_username=admin.username, note=body.note)
    db.commit()
    return ApiResponse.ok({"published": count})


@router.get(
    "/sources",
    response_model=ApiResponse[list[AdminSourceOut]],
    summary="来源管理列表",
)
def list_sources(
    admin: AdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[list[AdminSourceOut]]:
    return ApiResponse.ok(service.list_sources(db))


@router.get(
    "/audit-logs",
    response_model=ApiResponse[PageData[AdminAuditLogOut]],
    summary="审核日志",
)
def list_audit_logs(
    admin: AdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
    item_id: Annotated[int | None, Query()] = None,
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=MAX_PAGE_SIZE)] = DEFAULT_PAGE_SIZE,
) -> ApiResponse[PageData[AdminAuditLogOut]]:
    logs, total = service.list_audit_logs(db, item_id=item_id, page=page, page_size=page_size)
    pages = (total + page_size - 1) // page_size if total else 0
    return ApiResponse.ok(
        PageData[AdminAuditLogOut](
            items=logs, total=total, page=page, page_size=page_size, pages=pages
        )
    )
