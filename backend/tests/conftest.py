"""测试公共装置。

用独立的内存 SQLite 建库并导入同一份 seed 内容，
测试不会读写开发库 backend/yilian_cet.db。
"""

from __future__ import annotations

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.article import (
    Article,
    ArticleCategory,
    ArticleLevel,
    ArticleSentence,
    ArticleStatus,
    ContentSourceType,
)
from app.models.practice import (
    AuthorizationStatus,
    ExamType,
    QuestionDifficulty,
    QuestionSourceType,
    QuestionTopic,
    TranslationQuestion,
    VerificationStatus,
)
from scripts.seed_articles import seed_articles
from scripts.seed_practice import seed_practice

DRAFT_SLUG = "draft-sample"


def build_draft_article() -> Article:
    """一篇未发布文章，用于验证普通接口不会泄露草稿。"""
    article = Article(
        slug=DRAFT_SLUG,
        title="草稿示例",
        subtitle=None,
        summary="这是一篇尚未发布的文章，不应出现在列表中。",
        category=ArticleCategory.CHINESE_HISTORY,
        level=ArticleLevel.CET4_BASIC,
        estimated_minutes=5,
        source_type=ContentSourceType.ORIGINAL,
        source_label="平台原创练习素材，非历年真题",
        status=ArticleStatus.DRAFT,
    )
    article.sentences.append(
        ArticleSentence(
            paragraph_index=0,
            sentence_index=0,
            chinese_text="这是一句尚未发布的示例。",
            english_text="This is an unpublished sample.",
            sort_order=0,
        )
    )
    return article


@pytest.fixture(scope="session")
def test_engine():
    """内存库需要 StaticPool，否则每次连接都是新的空库。"""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return engine


# 以下 slug 只存在于测试夹具中，用于覆盖「待核验 / 未授权 / 仅内部使用」等边界
PENDING_EXAM_SLUG = "fixture-pending-exam"
VERIFIED_EXAM_SLUG = "fixture-verified-exam"
RESTRICTED_REF_SLUG = "fixture-restricted-reference"
NO_REFERENCE_SLUG = "fixture-no-reference"
INTERNAL_ONLY_SLUG = "fixture-internal-only"
PRIVATE_MATERIAL_SLUG = "fixture-private-material"
PRIVATE_MATERIAL_OLD_SLUG = "fixture-private-material-old"

FIXTURE_SOURCE = "测试夹具（非真实题目，仅用于自动化测试）"
FIXTURE_SOURCE_DESC = "由自动化测试构造，用于验证来源与授权规则的边界，不代表任何真实考题。"


def build_fixture_question(
    *,
    slug: str,
    title: str,
    source_type: QuestionSourceType = QuestionSourceType.PAST_EXAM,
    exam_year: int | None = 2021,
    exam_session: str | None = "2021年6月",
    verification_status: VerificationStatus = VerificationStatus.VERIFIED,
    verification_note: str | None = "测试夹具：核验依据说明",
    authorization_status: AuthorizationStatus = AuthorizationStatus.AUTHORIZED,
    reference_translation: str | None = None,
    reference_translation_authorized: bool = False,
    is_published: bool = True,
) -> TranslationQuestion:
    return TranslationQuestion(
        slug=slug,
        title=title,
        exam_type=ExamType.CET4,
        source_type=source_type,
        exam_year=exam_year,
        exam_session=exam_session,
        topic=QuestionTopic.TRADITIONAL_FESTIVALS,
        difficulty=QuestionDifficulty.CET4_ADVANCED,
        chinese_text="这是一段用于自动化测试的中文原文，长度足够通过校验，且不代表任何真实考题。",
        reference_translation=reference_translation,
        reference_translation_authorized=reference_translation_authorized,
        source_name=FIXTURE_SOURCE,
        source_description=FIXTURE_SOURCE_DESC,
        verification_status=verification_status,
        verification_note=verification_note,
        authorization_status=authorization_status,
        authorization_note="测试夹具：授权说明",
        is_published=is_published,
    )


@pytest.fixture(scope="session", autouse=True)
def seeded_engine(test_engine):
    factory = sessionmaker(bind=test_engine, expire_on_commit=False, class_=Session)
    with factory() as session:
        seed_articles(session)
        session.add(build_draft_article())
        seed_practice(session)

        # 已核验真题：唯一一条能进入正式列表的「真题」，带年份与批次
        session.add(
            build_fixture_question(
                slug=VERIFIED_EXAM_SLUG,
                title="夹具：已核验真题",
                reference_translation="Fixture reference translation.",
                reference_translation_authorized=True,
            )
        )
        # 待核验真题：不允许发布，因此列表与详情都看不到
        session.add(
            build_fixture_question(
                slug=PENDING_EXAM_SLUG,
                title="夹具：待核验真题",
                verification_status=VerificationStatus.PENDING,
                verification_note=None,
                is_published=False,
            )
        )
        # 已发布但参考译文未授权
        session.add(
            build_fixture_question(
                slug=RESTRICTED_REF_SLUG,
                title="夹具：译文未授权",
                source_type=QuestionSourceType.MOCK,
                exam_year=None,
                exam_session=None,
                verification_status=VerificationStatus.PENDING,
                verification_note=None,
                reference_translation="Fixture reference that must not be exposed.",
                reference_translation_authorized=False,
            )
        )
        # 已发布但没有参考译文
        session.add(
            build_fixture_question(
                slug=NO_REFERENCE_SLUG,
                title="夹具：无参考译文",
                source_type=QuestionSourceType.MOCK,
                exam_year=None,
                exam_session=None,
                verification_status=VerificationStatus.PENDING,
                verification_note=None,
            )
        )
        # 仅内部使用：可站内展示，但前端要提示使用范围
        session.add(
            build_fixture_question(
                slug=INTERNAL_ONLY_SLUG,
                title="夹具：仅内部使用",
                source_type=QuestionSourceType.TEXTBOOK_EXERCISE,
                exam_year=None,
                exam_session=None,
                verification_status=VerificationStatus.PENDING,
                verification_note=None,
                authorization_status=AuthorizationStatus.INTERNAL_ONLY,
                reference_translation="Internal only reference.",
                reference_translation_authorized=True,
            )
        )
        # 私人材料：internal_only + 未发布。只能从私人入口看到，
        # 公开列表 / 公开详情 / 年份筛选都必须当它不存在。
        session.add(
            build_fixture_question(
                slug=PRIVATE_MATERIAL_SLUG,
                title="夹具：私人材料",
                exam_year=2024,
                exam_session="2024年6月",
                verification_status=VerificationStatus.PENDING,
                verification_note="待核验：仅整理者标注，无可比对材料。",
                authorization_status=AuthorizationStatus.INTERNAL_ONLY,
                reference_translation="Private reference that must not be exposed.",
                reference_translation_authorized=False,
                is_published=False,
            )
        )
        # 另一条更早批次的私人材料，用于验证「按批次倒序」不是按字符串排
        # （「2023年3月」的字典序大于「2023年12月」，排错就会把 3 月放到 12 月前面）
        session.add(
            build_fixture_question(
                slug=PRIVATE_MATERIAL_OLD_SLUG,
                title="夹具：私人材料（较早批次）",
                exam_year=2023,
                exam_session="2023年3月",
                verification_status=VerificationStatus.PENDING,
                verification_note=None,
                authorization_status=AuthorizationStatus.INTERNAL_ONLY,
                is_published=False,
            )
        )
        session.commit()
    return test_engine


@pytest.fixture()
def session(seeded_engine) -> Generator[Session, None, None]:
    factory = sessionmaker(bind=seeded_engine, expire_on_commit=False, class_=Session)
    db = factory()
    try:
        yield db
    finally:
        db.rollback()
        db.close()


@pytest.fixture()
def client(seeded_engine) -> Generator[TestClient, None, None]:
    factory = sessionmaker(bind=seeded_engine, expire_on_commit=False, class_=Session)

    def override_get_db() -> Generator[Session, None, None]:
        db = factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    # 不进入 with 上下文，避免触发 lifespan 里的启动日志
    test_client = TestClient(app)
    try:
        yield test_client
    finally:
        app.dependency_overrides.clear()
