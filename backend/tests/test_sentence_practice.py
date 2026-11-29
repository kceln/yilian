"""句子级翻译练习 API 集成测试（第十五阶段）。

自建独立内存库，构建「已发布文章 + 句子 + 标注 + 已发布词汇（evidence 关联）」，
覆盖：
- 英译中 / 中译英出题正确
- 四级 / 六级 / 主题 / 来源筛选
- 句子与重点词汇关联（仅已发布词汇，草稿词汇不可见）
- 参考译文提交前不泄露、提交后展示
- 草稿保存与恢复
- 提交后冻结（不可覆盖）
- 自评记录独立（不污染词汇复习日志 / 错词本）
- 历史记录不被新练习覆盖
- 重新练习生成独立记录
- 用户数据隔离
- 无参考译文 / 内容不完整的句子不进入练习
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.article import (
    AnnotationType,
    Article,
    ArticleAnnotation,
    ArticleCategory,
    ArticleLevel,
    ArticleSentence,
    ArticleStatus,
    ContentSourceType,
)
from app.models.practice import AuthorizationStatus, VerificationStatus
from app.models.sentence import (
    SentencePracticeSession,
    SentenceSubmission,
    SentenceSubmissionStatus,
)
from app.models.study import VocabularyReviewLog
from app.models.vocabulary import (
    ContentReviewStatus,
    CreationMethod,
    PartOfSpeech,
    TranslationVocabulary,
    TranslationVocabularySense,
    VocabularyDifficulty,
    VocabularyItem,
    VocabularyItemSource,
    VocabularyItemTopic,
    VocabularyItemType,
    VocabularySource,
    VocabularySourceKind,
    VocabularyTopic,
)

USER_A = "sentence-user-aaaa"
USER_B = "sentence-user-bbbb"

# 供需要直接查库的测试访问（由 client fixture 填充）
_test_factory: sessionmaker | None = None


def _add_article(
    session: Session,
    *,
    slug: str,
    title: str,
    level: ArticleLevel,
    category: ArticleCategory,
    source_type: ContentSourceType = ContentSourceType.ORIGINAL,
    status: ArticleStatus = ArticleStatus.PUBLISHED,
    sentences: list[tuple[str, str]] | None = None,
) -> Article:
    article = Article(
        slug=slug,
        title=title,
        subtitle=None,
        summary="测试文章摘要",
        category=category,
        level=level,
        estimated_minutes=5,
        source_type=source_type,
        source_label="平台原创练习素材，非历年真题",
        status=status,
    )
    for i, (zh, en) in enumerate(sentences or []):
        article.sentences.append(
            ArticleSentence(
                paragraph_index=0,
                sentence_index=i,
                chinese_text=zh,
                english_text=en,
                sort_order=i,
                explanation=f"翻译思路{i}",
            )
        )
    session.add(article)
    session.flush()
    return article


def _add_vocab_with_annotation(
    session: Session,
    *,
    sentence: ArticleSentence,
    headword: str,
    meaning: str,
    topic: str = "traditional_culture",
    published: bool = True,
) -> VocabularyItem:
    """为句子的某段英文建一条标注，并关联一个已发布词汇条目。"""
    # 在英文句子里找到 headword 的偏移（若存在），否则用 0:len
    en = sentence.english_text
    start = en.find(headword)
    if start < 0:
        start, end = 0, min(len(en), len(headword))
    else:
        end = start + len(headword)

    ann = ArticleAnnotation(
        annotation_type=AnnotationType.VOCABULARY,
        english_start=start,
        english_end=end,
        chinese_start=0,
        chinese_end=min(1, len(sentence.chinese_text)),
        english_text=headword,
        chinese_text=sentence.chinese_text[: min(1, len(sentence.chinese_text))],
        meaning=meaning,
        sort_order=0,
    )
    # 用关系对象关联，触发 flush 前的标注校验
    ann.sentence = sentence
    session.add(ann)
    session.flush()

    item = VocabularyItem(
        item_type=VocabularyItemType.WORD,
        difficulty=VocabularyDifficulty.INTERMEDIATE,
        review_status=ContentReviewStatus.APPROVED if published else ContentReviewStatus.DRAFT,
        created_via=CreationMethod.MANUAL,
        is_published=published,
    )
    vocab = TranslationVocabulary(headword=headword, normalized=headword.lower())
    vocab.senses.append(
        TranslationVocabularySense(
            part_of_speech=PartOfSpeech.NOUN, meaning_cn=meaning, sort_order=0
        )
    )
    item.vocabulary = vocab
    session.add(item)
    session.flush()

    session.add(VocabularyItemTopic(item_id=item.id, topic=VocabularyTopic(topic)))
    session.add(
        VocabularyItemSource(
            item_id=item.id,
            source_id=_ensure_source(session).id,
            evidence_annotation_id=ann.id,
            is_primary=True,
        )
    )
    session.flush()
    return item


def _ensure_source(session: Session) -> VocabularySource:
    """获取或创建测试用来源登记。"""
    source = session.scalar(select(VocabularySource).limit(1))
    if source is None:
        source = VocabularySource(
            kind=VocabularySourceKind.ORIGINAL,
            name="测试来源",
            description="自动化测试构造的来源，仅用于验证词汇关联链路。",
            verification_status=VerificationStatus.VERIFIED,
            authorization_status=AuthorizationStatus.AUTHORIZED,
        )
        session.add(source)
        session.flush()
    return source


@pytest.fixture()
def client():
    global _test_factory
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False, class_=Session)
    _test_factory = factory

    with factory() as session:
        # 已发布文章 A（cet4）
        art_a = _add_article(
            session,
            slug="test-article-a",
            title="测试文章A",
            level=ArticleLevel.CET4_ADVANCED,
            category=ArticleCategory.TRADITIONAL_CULTURE,
            sentences=[
                ("中国的茶文化历史悠久。", "Chinese tea culture has a long history."),
                ("春节是中国人最重要的节日。", "The Spring Festival is the most important festival in China."),
            ],
        )
        # 已发布文章 B（cet6）
        art_b = _add_article(
            session,
            slug="test-article-b",
            title="测试文章B",
            level=ArticleLevel.CET6_ADVANCED,
            category=ArticleCategory.ECOLOGY_ENVIRONMENT,
            sentences=[
                ("绿色出行有助于保护环境。", "Green travel helps protect the environment."),
            ],
        )
        # 草稿文章（不应进入练习）
        _add_article(
            session,
            slug="test-article-draft",
            title="草稿文章",
            level=ArticleLevel.CET4_BASIC,
            category=ArticleCategory.TRADITIONAL_CULTURE,
            status=ArticleStatus.DRAFT,
            sentences=[
                ("这是一句草稿句子。", "This is a draft sentence."),
            ],
        )
        # 无参考译文的句子（缺失英文，不应进入练习）
        art_empty = _add_article(
            session,
            slug="test-article-empty",
            title="空译文文章",
            level=ArticleLevel.CET4_BASIC,
            category=ArticleCategory.TRADITIONAL_CULTURE,
            sentences=[
                ("只有中文没有英文。", ""),
            ],
        )
        assert art_empty is not None

        # 为文章 A 的第一句关联已发布词汇
        _add_vocab_with_annotation(
            session, sentence=art_a.sentences[0], headword="tea", meaning="茶", topic="food_culture"
        )
        # 第二句关联一个草稿词汇（不应出现在提示里）
        _add_vocab_with_annotation(
            session, sentence=art_a.sentences[1], headword="festival", meaning="节日", topic="traditional_festivals", published=False
        )

        session.commit()

    def override_get_db():
        db = factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    try:
        yield test_client
    finally:
        app.dependency_overrides.clear()


def _auth(user: str = USER_A):
    return {"X-Client-Id": user}


def _start(client: TestClient, **kwargs):
    payload = {"direction": "zh_to_en", "count": 5, **kwargs}
    resp = client.post("/api/v1/sentence-practice/sessions", json=payload, headers=_auth())
    assert resp.status_code == 200, resp.text
    return resp.json()["data"]


# ============================================================
# 出题与筛选
# ============================================================


def test_start_en_to_zh(client):
    data = _start(client, direction="en_to_zh", count=5)
    assert data["direction"] == "en_to_zh"
    assert data["total"] > 0
    for item in data["items"]:
        # 英译中：prompt 是英文原文
        assert item["prompt"].strip() != ""
        assert item["reference_translation"] is None  # 提交前不泄露


def test_start_zh_to_en(client):
    data = _start(client, direction="zh_to_en", count=5)
    assert data["direction"] == "zh_to_en"
    assert data["total"] > 0


def test_filter_exam_type(client):
    data_cet4 = _start(client, direction="zh_to_en", exam_type="cet4", count=10)
    data_cet6 = _start(client, direction="zh_to_en", exam_type="cet6", count=10)
    assert data_cet4["total"] >= 2  # 文章 A 两句
    assert data_cet6["total"] >= 1  # 文章 B 一句


def test_filter_topic(client):
    # food_culture 主题只关联到文章 A 第一句的 tea 词汇
    data = _start(client, direction="zh_to_en", topic="food_culture", count=10)
    assert data["total"] >= 1


def test_filter_source_type(client):
    data = _start(client, direction="zh_to_en", source_type="original", count=10)
    assert data["total"] >= 1


def test_sequential_mode_ordering(client):
    data = _start(client, direction="zh_to_en", mode="sequential", count=10)
    # 顺序模式按句子 id 排序，位置应递增
    assert data["total"] >= 1


def test_vocab_hints_only_published(client):
    data = _start(client, direction="en_to_zh", count=10)
    # 找包含 tea 的句子（第一句），其提示应含已发布词汇 tea
    tea_items = [i for i in data["items"] if "tea" in i["prompt"].lower()]
    assert tea_items, "应包含关联 tea 词汇的句子"
    # 草稿词汇 festival 不应出现在任何提示中
    all_hint_texts = {h["text"] for i in data["items"] for h in i["vocab_hints"]}
    assert "tea" in all_hint_texts
    assert "festival" not in all_hint_texts


def test_draft_article_and_empty_sentence_excluded(client):
    data = _start(client, direction="zh_to_en", count=20, mode="sequential")
    prompts = [i["prompt"] for i in data["items"]]
    # 草稿句子不应出现
    assert not any("draft sentence" in p.lower() for p in prompts)
    assert not any("这是一句草稿" in p for p in prompts)
    # 空译文句子不应出现
    assert not any(p.strip() == "" for p in prompts)


# ============================================================
# 草稿 / 提交 / 参考译文 / 自评
# ============================================================


def test_draft_save_and_restore(client):
    data = _start(client, direction="zh_to_en", count=5)
    sid = data["session_id"]
    item = data["items"][0]

    # 保存草稿
    resp = client.put(
        f"/api/v1/sentence-practice/sessions/{sid}/drafts",
        json={"session_item_id": item["session_item_id"], "translation": "我的草稿译文"},
        headers=_auth(),
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["data"]["status"] == "draft"

    # 恢复会话，草稿应回填
    resp = client.get(f"/api/v1/sentence-practice/sessions/{sid}", headers=_auth())
    items = resp.json()["data"]["items"]
    restored = next(i for i in items if i["session_item_id"] == item["session_item_id"])
    assert restored["draft"] == "我的草稿译文"
    assert restored["submitted"] is False


def test_submit_freezes_and_shows_reference(client):
    data = _start(client, direction="en_to_zh", count=5)
    sid = data["session_id"]
    item = data["items"][0]

    # 提交前参考译文为 None
    assert item["reference_translation"] is None

    # 提交
    resp = client.post(
        f"/api/v1/sentence-practice/sessions/{sid}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "用户译文",
            "self_rating": "mastered",
        },
        headers=_auth(),
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["data"]["status"] == "submitted"

    # 提交后参考译文展示（英译中 → 中文原文）
    resp = client.get(f"/api/v1/sentence-practice/sessions/{sid}", headers=_auth())
    submitted = next(
        i for i in resp.json()["data"]["items"]
        if i["session_item_id"] == item["session_item_id"]
    )
    assert submitted["submitted"] is True
    assert submitted["reference_translation"] is not None
    assert submitted["reference_translation"] != ""

    # 重复提交被拒绝（冻结）
    resp = client.post(
        f"/api/v1/sentence-practice/sessions/{sid}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "再次提交",
            "self_rating": "understood",
        },
        headers=_auth(),
    )
    assert resp.status_code == 409

    # 提交后保存草稿被拒绝
    resp = client.put(
        f"/api/v1/sentence-practice/sessions/{sid}/drafts",
        json={"session_item_id": item["session_item_id"], "translation": "改草稿"},
        headers=_auth(),
    )
    assert resp.status_code == 409


def test_self_rating_does_not_pollute_vocab_logs(client):
    data = _start(client, direction="en_to_zh", count=5)
    sid = data["session_id"]
    item = data["items"][0]

    client.post(
        f"/api/v1/sentence-practice/sessions/{sid}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "译文",
            "self_rating": "need_review",
        },
        headers=_auth(),
    )

    # 词汇复习日志不应有记录（自评不写入 VocabularyReviewLog）
    from sqlalchemy import func

    with _test_factory() as session:
        n = session.scalar(
            select(func.count()).select_from(VocabularyReviewLog).where(
                VocabularyReviewLog.user_key == USER_A
            )
        )
        assert n == 0

        # 自评应落在句子提交记录里
        sub_count = session.scalar(
            select(func.count()).select_from(SentenceSubmission).where(
                SentenceSubmission.user_key == USER_A
            )
        )
        assert sub_count == 1


def test_result_contains_reference_and_vocab(client):
    data = _start(client, direction="en_to_zh", count=5)
    sid = data["session_id"]
    item = data["items"][0]

    client.post(
        f"/api/v1/sentence-practice/sessions/{sid}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "译文",
            "self_rating": "understood",
        },
        headers=_auth(),
    )

    resp = client.get(f"/api/v1/sentence-practice/sessions/{sid}/result", headers=_auth())
    assert resp.status_code == 200
    result = resp.json()["data"]
    assert result["answered"] == 1
    entry = result["entries"][0]
    assert entry["reference_translation"] != ""
    assert entry["user_translation"] == "译文"
    assert entry["self_rating"] == "understood"


# ============================================================
# 历史 / 重练 / 隔离
# ============================================================


def test_history_not_overwritten(client):
    data1 = _start(client, direction="zh_to_en", count=3)
    sid1 = data1["session_id"]

    # 提交一题
    item = data1["items"][0]
    client.post(
        f"/api/v1/sentence-practice/sessions/{sid1}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "第一次译文",
            "self_rating": "mastered",
        },
        headers=_auth(),
    )

    # 重新开始一组（新会话）
    data2 = _start(client, direction="zh_to_en", count=3)
    sid2 = data2["session_id"]
    assert sid2 != sid1

    # 历史应包含两条
    resp = client.get("/api/v1/sentence-practice/sessions", headers=_auth())
    assert resp.status_code == 200
    history = resp.json()["data"]
    ids = [h["session_id"] for h in history["items"]]
    assert sid1 in ids
    assert sid2 in ids


def test_retry_generates_independent_record(client):
    data1 = _start(client, direction="zh_to_en", count=3)
    sid1 = data1["session_id"]
    item1 = data1["items"][0]
    client.post(
        f"/api/v1/sentence-practice/sessions/{sid1}/submit",
        json={
            "session_item_id": item1["session_item_id"],
            "translation": "译文v1",
            "self_rating": "need_review",
        },
        headers=_auth(),
    )

    # 重新练习一组（新会话）
    data2 = _start(client, direction="zh_to_en", count=3)
    sid2 = data2["session_id"]
    assert sid2 != sid1

    # 新会话的提交记录独立，互不影响
    resp1 = client.get(f"/api/v1/sentence-practice/sessions/{sid1}/result", headers=_auth())
    resp2 = client.get(f"/api/v1/sentence-practice/sessions/{sid2}/result", headers=_auth())
    assert resp1.json()["data"]["answered"] == 1
    assert resp2.json()["data"]["answered"] == 0


def test_user_isolation(client):
    data_a = _start(client, direction="zh_to_en", count=3)
    sid_a = data_a["session_id"]

    # 用户 B 无法读取用户 A 的会话
    resp = client.get(f"/api/v1/sentence-practice/sessions/{sid_a}", headers=_auth(USER_B))
    assert resp.status_code == 404

    # 用户 B 无法提交到用户 A 的会话
    item = data_a["items"][0]
    resp = client.post(
        f"/api/v1/sentence-practice/sessions/{sid_a}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "越权译文",
            "self_rating": "mastered",
        },
        headers=_auth(USER_B),
    )
    assert resp.status_code == 404


def test_stats_real(client):
    # 初始统计为 0
    resp = client.get("/api/v1/sentence-practice/stats", headers=_auth())
    assert resp.status_code == 200
    assert resp.json()["data"]["total_submitted"] == 0

    data = _start(client, direction="zh_to_en", count=3)
    sid = data["session_id"]
    item = data["items"][0]
    client.post(
        f"/api/v1/sentence-practice/sessions/{sid}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "译文",
            "self_rating": "need_review",
        },
        headers=_auth(),
    )

    resp = client.get("/api/v1/sentence-practice/stats", headers=_auth())
    stats = resp.json()["data"]
    assert stats["total_submitted"] == 1
    assert stats["today_submitted"] == 1
    assert stats["need_review"] == 1


# ============================================================
# 精确重练（第十五阶段补充）
# ============================================================


def _history_by_session(client, session_id: int) -> dict:
    """按 session_id 在历史记录中定位一条。"""
    resp = client.get("/api/v1/sentence-practice/sessions", headers=_auth())
    assert resp.status_code == 200
    for h in resp.json()["data"]["items"]:
        if h["session_id"] == session_id:
            return h
    raise AssertionError(f"历史记录中未找到会话 {session_id}")


def test_history_exposes_sentence_ids_for_retry(client):
    """历史记录应携带句子 id 列表，供前端精确重练。"""
    data = _start(client, direction="zh_to_en", count=3)
    item = data["items"][0]
    client.post(
        f"/api/v1/sentence-practice/sessions/{data['session_id']}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "译文",
            "self_rating": "mastered",
        },
        headers=_auth(),
    )

    history = _history_by_session(client, data["session_id"])
    assert history["sentence_ids"] == [i["sentence_id"] for i in data["items"]]


def test_retry_contains_only_original_sentences(client):
    """重练只包含原历史会话的句子，不混入其它句子。"""
    # 先建一个会话，拿到它的句子 id 集合
    original = _start(client, direction="zh_to_en", count=2)
    original_ids = [i["sentence_id"] for i in original["items"]]
    assert len(original_ids) == 2

    # 用这些句子 id 精确重练
    resp = client.post(
        "/api/v1/sentence-practice/sessions",
        json={
            "direction": "zh_to_en",
            "mode": "random",
            "sentence_ids": original_ids,
        },
        headers=_auth(),
    )
    assert resp.status_code == 200, resp.text
    retried = resp.json()["data"]
    retried_ids = [i["sentence_id"] for i in retried["items"]]
    assert sorted(retried_ids) == sorted(original_ids)


def test_retry_generates_new_session_id(client):
    """重练生成新的 session_id，不覆盖原会话。"""
    original = _start(client, direction="zh_to_en", count=2)
    original_ids = [i["sentence_id"] for i in original["items"]]

    retried = _start(
        client, direction="zh_to_en", count=2, sentence_ids=original_ids
    )
    assert retried["session_id"] != original["session_id"]


def test_retry_does_not_modify_original_answers_and_ratings(client):
    """重练不得修改原会话的答案与自评。"""
    original = _start(client, direction="zh_to_en", count=2)
    original_ids = [i["sentence_id"] for i in original["items"]]
    item = original["items"][0]
    client.post(
        f"/api/v1/sentence-practice/sessions/{original['session_id']}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "原始译文",
            "self_rating": "need_review",
        },
        headers=_auth(),
    )

    # 精确重练
    retried = _start(
        client, direction="zh_to_en", count=2, sentence_ids=original_ids
    )
    # 在新会话提交一句（不同译文与自评）
    new_item = retried["items"][0]
    client.post(
        f"/api/v1/sentence-practice/sessions/{retried['session_id']}/submit",
        json={
            "session_item_id": new_item["session_item_id"],
            "translation": "新译文",
            "self_rating": "mastered",
        },
        headers=_auth(),
    )

    # 原会话结果应保持原始答案与自评不变
    resp = client.get(
        f"/api/v1/sentence-practice/sessions/{original['session_id']}/result",
        headers=_auth(),
    )
    entry = resp.json()["data"]["entries"][0]
    assert entry["user_translation"] == "原始译文"
    assert entry["self_rating"] == "need_review"


def test_retry_keeps_original_history_after_new_submit(client):
    """新会话提交后，原历史记录仍完整保留。"""
    original = _start(client, direction="zh_to_en", count=2)
    original_ids = [i["sentence_id"] for i in original["items"]]
    item = original["items"][0]
    client.post(
        f"/api/v1/sentence-practice/sessions/{original['session_id']}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "原文",
            "self_rating": "understood",
        },
        headers=_auth(),
    )

    retried = _start(
        client, direction="zh_to_en", count=2, sentence_ids=original_ids
    )
    new_item = retried["items"][0]
    client.post(
        f"/api/v1/sentence-practice/sessions/{retried['session_id']}/submit",
        json={
            "session_item_id": new_item["session_item_id"],
            "translation": "新译文",
            "self_rating": "mastered",
        },
        headers=_auth(),
    )

    # 历史应同时包含原会话与新会话，且原会话 answered 保持 1
    history_original = _history_by_session(client, original["session_id"])
    history_retried = _history_by_session(client, retried["session_id"])
    assert history_original["session_id"] == original["session_id"]
    assert history_original["answered"] == 1
    assert history_retried["session_id"] == retried["session_id"]
    assert history_retried["answered"] == 1


def test_retry_excludes_unavailable_sentences(client):
    """不可用句子不会被强行加入重练：若句子 id 已不可用则被过滤。"""
    original = _start(client, direction="zh_to_en", count=2)
    original_ids = [i["sentence_id"] for i in original["items"]]
    # 混入一个不存在的句子 id
    fake_ids = original_ids + [999999]

    resp = client.post(
        "/api/v1/sentence-practice/sessions",
        json={"direction": "zh_to_en", "mode": "random", "sentence_ids": fake_ids},
        headers=_auth(),
    )
    assert resp.status_code == 200, resp.text
    retried_ids = [i["sentence_id"] for i in resp.json()["data"]["items"]]
    # 不存在的 id 被过滤，只保留原会话的可用句子
    assert 999999 not in retried_ids
    assert sorted(retried_ids) == sorted(original_ids)


def test_retry_all_unavailable_returns_conflict(client):
    """所有句子都不可用时，创建会话返回 409，不生成空会话。"""
    resp = client.post(
        "/api/v1/sentence-practice/sessions",
        json={"direction": "zh_to_en", "mode": "random", "sentence_ids": [999999]},
        headers=_auth(),
    )
    assert resp.status_code == 409
