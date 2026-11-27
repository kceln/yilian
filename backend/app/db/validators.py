"""写入期数据校验：把内容校验挂到 SQLAlchemy 会话的 flush 前钩子。

这样无论数据来自 seed 脚本、将来的内容管理后台还是其他导入工具，
只要经过 ORM 写入就会被校验，不依赖调用方自觉。
"""

from __future__ import annotations

import logging
from collections import defaultdict
from datetime import UTC, datetime

from sqlalchemy import event
from sqlalchemy.orm import Session

from app.models.article import ArticleAnnotation, ArticleSentence
from app.models.practice import (
    AttemptStatus,
    AuthorizationStatus,
    GradingStatus,
    QuestionSourceType,
    TranslationAttempt,
    TranslationGrading,
    TranslationQuestion,
    VerificationStatus,
)
from app.services.content_validation import (
    ContentValidationError,
    Span,
    validate_annotation_fields,
    validate_span_uniqueness,
)

logger = logging.getLogger(__name__)


def _describe(annotation: ArticleAnnotation) -> str:
    sentence = annotation.sentence
    if sentence is None:
        return f"标注「{annotation.english_text}」"
    return (
        f"第 {sentence.paragraph_index + 1} 段第 {sentence.sentence_index + 1} 句"
        f"的标注「{annotation.english_text}」"
    )


def _collect_pending(session: Session) -> list[ArticleAnnotation]:
    pending: list[ArticleAnnotation] = [
        obj for obj in session.new if isinstance(obj, ArticleAnnotation)
    ]
    pending.extend(
        obj
        for obj in session.dirty
        if isinstance(obj, ArticleAnnotation) and session.is_modified(obj)
    )
    return pending


def validate_pending_annotations(session: Session) -> None:
    """校验本次 flush 涉及的标注（含与库中已有标注的重叠检查）。"""
    pending = _collect_pending(session)
    if not pending:
        return

    grouped: dict[int, list[ArticleAnnotation]] = defaultdict(list)
    sentences: dict[int, ArticleSentence] = {}
    for annotation in pending:
        sentence = annotation.sentence
        if sentence is None:
            raise ContentValidationError(
                f"标注「{annotation.english_text}」没有关联到任何句子"
            )
        key = id(sentence)
        sentences[key] = sentence
        grouped[key].append(annotation)

    for key, items in grouped.items():
        sentence = sentences[key]

        # 逐条校验位置合法性
        for annotation in items:
            validate_annotation_fields(
                label=_describe(annotation),
                english_source=sentence.english_text,
                chinese_source=sentence.chinese_text,
                english_start=annotation.english_start,
                english_end=annotation.english_end,
                english_text=annotation.english_text,
                chinese_start=annotation.chinese_start,
                chinese_end=annotation.chinese_end,
                chinese_text=annotation.chinese_text,
            )

        # 与库中已有标注合并后再做重叠校验
        existing = {
            sibling.id: sibling
            for sibling in sentence.annotations
            if sibling.id is not None
        }
        merged = list(existing.values())
        merged.extend(items)

        validate_span_uniqueness(
            f"第 {sentence.paragraph_index + 1} 段第 {sentence.sentence_index + 1} 句英文",
            [
                Span(
                    start=item.english_start,
                    end=item.english_end,
                    label=item.english_text,
                )
                for item in merged
            ],
        )
        validate_span_uniqueness(
            f"第 {sentence.paragraph_index + 1} 段第 {sentence.sentence_index + 1} 句中文",
            [
                Span(
                    start=item.chinese_start,
                    end=item.chinese_end,
                    label=item.chinese_text,
                )
                for item in merged
            ],
        )


def register_content_validators() -> None:
    """注册全局 flush 前校验（幂等，重复调用不会重复注册）。"""
    if event.contains(Session, "before_flush", _on_before_flush):
        return
    event.listen(Session, "before_flush", _on_before_flush)
    logger.debug("已注册重点标注写入校验")


# ============================================================
# 题库：来源真实性与展示授权
#
# 这些规则故意放在 flush 前而不是接口层：无论数据来自 seed 脚本、批量导入
# 还是将来的内容后台，只要想写进库就必须先满足它们，避免「某个入口忘了校验」
# 导致编造的真题或未授权内容上线。
# ============================================================

MIN_CHINESE_LENGTH = 10
MIN_EXAM_YEAR = 2000


def _collect_dirty(session: Session, model: type) -> list:
    pending = [obj for obj in session.new if isinstance(obj, model)]
    pending.extend(
        obj for obj in session.dirty if isinstance(obj, model) and session.is_modified(obj)
    )
    return pending


def validate_question(question: TranslationQuestion) -> None:
    """校验一道题目的来源信息与展示资格。"""
    text = (question.chinese_text or "").strip()
    if len(text) < MIN_CHINESE_LENGTH:
        raise ContentValidationError(
            f"题目「{question.title}」的中文原文过短（{len(text)} 字），"
            f"整段翻译至少需要 {MIN_CHINESE_LENGTH} 个字符"
        )

    if not (question.source_name or "").strip():
        raise ContentValidationError(f"题目「{question.title}」缺少来源名称")
    if not (question.source_description or "").strip():
        raise ContentValidationError(f"题目「{question.title}」缺少来源说明")

    current_year = datetime.now(UTC).year

    if question.source_type is QuestionSourceType.PAST_EXAM:
        if question.exam_year is None:
            raise ContentValidationError(
                f"真题「{question.title}」必须填写可核实的年份"
            )
        if not (MIN_EXAM_YEAR <= question.exam_year <= current_year):
            raise ContentValidationError(
                f"真题「{question.title}」的年份 {question.exam_year} 不合理，"
                f"应在 {MIN_EXAM_YEAR}—{current_year} 之间"
            )
        if not (question.exam_session or "").strip():
            raise ContentValidationError(
                f"真题「{question.title}」必须填写考试批次（如 2021年6月）"
            )
        if (
            question.verification_status is VerificationStatus.VERIFIED
            and not (question.verification_note or "").strip()
        ):
            raise ContentValidationError(
                f"真题「{question.title}」标记为已核验，必须写明核验依据"
            )
    else:
        # 非真题不得携带年份 / 批次，否则会被误读成真题
        if question.exam_year is not None or question.exam_session is not None:
            raise ContentValidationError(
                f"题目「{question.title}」的来源是"
                f"{question.source_type.value}，不允许填写考试年份或批次"
            )

    if not question.is_published:
        return

    # ---------- 以下只针对「要对外展示」的题目 ----------
    if question.verification_status is VerificationStatus.REJECTED:
        raise ContentValidationError(
            f"题目「{question.title}」核验未通过，不能发布"
        )
    if (
        question.source_type is QuestionSourceType.PAST_EXAM
        and question.verification_status is not VerificationStatus.VERIFIED
    ):
        raise ContentValidationError(
            f"真题「{question.title}」尚未完成核验，不能进入正式真题列表"
        )
    if question.authorization_status in (
        AuthorizationStatus.PENDING,
        AuthorizationStatus.UNAUTHORIZED,
    ):
        raise ContentValidationError(
            f"题目「{question.title}」的授权状态为"
            f"{question.authorization_status.value}，不能公开展示原文"
        )
    if (
        question.reference_translation_authorized
        and question.authorization_status is AuthorizationStatus.UNAUTHORIZED
    ):
        raise ContentValidationError(
            f"题目「{question.title}」的原文未授权，参考译文也不能标记为可展示"
        )


def validate_attempt(attempt: TranslationAttempt) -> None:
    """草稿与提交状态必须自洽。"""
    if attempt.status is AttemptStatus.SUBMITTED:
        if attempt.submitted_at is None:
            raise ContentValidationError("已提交的练习记录必须带有提交时间")
        if not (attempt.answer_text or "").strip():
            raise ContentValidationError("译文为空，不能提交")
    elif attempt.submitted_at is not None:
        raise ContentValidationError("草稿状态不应带有提交时间")


def validate_grading(grading: TranslationGrading) -> None:
    """批改记录必须自洽：成功要有分数，失败要有原因，两者不能同时成立。

    这条规则的目的很直接：**不允许出现「状态是失败，却带着一个 12 分」的行**。
    一旦数据库层面拒绝了这种组合，前端就不可能出现「批改失败但显示了分数」
    或者「批改成功但分数是编的」。
    """
    if not (grading.model_provider or "").strip():
        raise ContentValidationError(f"批改记录 {grading.id} 缺少模型供应商")
    if not (grading.model_name or "").strip():
        raise ContentValidationError(f"批改记录 {grading.id} 缺少模型名称")
    if not (grading.prompt_version or "").strip():
        raise ContentValidationError(f"批改记录 {grading.id} 缺少提示词版本")

    max_score = grading.max_score or 15
    if max_score <= 0:
        raise ContentValidationError(f"批改记录 {grading.id} 的满分不合法：{max_score}")

    if grading.grading_status is GradingStatus.SUCCEEDED:
        if grading.total_score is None:
            raise ContentValidationError(
                f"批改记录 {grading.id} 标记为成功，却没有总分"
            )
        if not (0 <= grading.total_score <= max_score):
            raise ContentValidationError(
                f"批改记录 {grading.id} 的总分 {grading.total_score} "
                f"超出 0—{max_score} 范围"
            )
        if not (grading.overall_comment or "").strip():
            raise ContentValidationError(
                f"批改记录 {grading.id} 标记为成功，却没有整体评价"
            )
        if (grading.error_message or "").strip():
            raise ContentValidationError(
                f"批改记录 {grading.id} 标记为成功，不应同时携带错误信息"
            )
    else:
        # running / failed 都不允许带分数，避免「失败也显示一个数字」
        if grading.total_score is not None:
            raise ContentValidationError(
                f"批改记录 {grading.id} 尚未成功，不能带总分"
            )
        if grading.grading_status is GradingStatus.FAILED and not (
            grading.error_message or ""
        ).strip():
            raise ContentValidationError(
                f"批改记录 {grading.id} 标记为失败，必须写明失败原因"
            )


def validate_pending_practice(session: Session) -> None:
    for question in _collect_dirty(session, TranslationQuestion):
        validate_question(question)
    for attempt in _collect_dirty(session, TranslationAttempt):
        validate_attempt(attempt)
    for grading in _collect_dirty(session, TranslationGrading):
        validate_grading(grading)


def _on_before_flush(session: Session, flush_context, instances) -> None:  # noqa: ANN001
    validate_pending_annotations(session)
    validate_pending_practice(session)
