"""词汇专项练习业务逻辑（第十三阶段）。

与「单词背诵」（`study_service`，自评模式）不同，专项练习是**自动判分**的
选择题：系统出题，用户四选一，后端判定对错并把结果写进复习日志，衔接同一套
间隔复习算法与错词本。

核心设计
--------
1. **复用底层结构，不新建表**。会话用 `VocabularyStudySession`（`kind=drill`）、
   题目用 `VocabularyStudySessionItem`（`payload` 存题面 / 选项 / 正确答案快照）、
   作答用 `VocabularyReviewLog`（`grading_mode=auto`、`is_correct` 由后端判定）。
   背诵（`grading_mode=self`、自评 Rating）与专项练习（`grading_mode=auto`、
   自动判对错）靠这两个字段区分，互不覆盖。
2. **干扰项来自真实词库**。每道题的三个干扰项都从已发布词汇中采样，
   且与正确答案不同、彼此不同、释义不重复，避免「明显无效选项」。
   凑不满 4 个有效选项的词条**不生成题目**，而不是拿垃圾选项硬凑。
3. **只练已发布内容**。草稿 / 待审核 / 未通过 / 已下架一律视为不存在，
   与 `vocabulary_service.public_conditions()` 保持一致。
4. **判分映射到复习算法**。答对映射为 `Rating.KNOWN`，答错映射为
   `Rating.FORGOT`，交由 `app.core.review.apply_rating` 推进 / 降级档位、
   更新掌握状态与错词本，因此「同一天重复练习不能绕过档位推进限制」这条
   规则天然成立（与背诵共用 `last_advanced_on` 同日只推进一次的约束）。
5. **幂等**。每道题的作答携带 `client_event_id`，`(user_key, client_event_id)`
   唯一，重复提交返回第一次结果，不重复写日志、不重复推进档位。
"""

from __future__ import annotations

import logging
import random
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.review import (
    ALGORITHM_VERSION,
    apply_rating,
    due_before_tomorrow,
    today_str,
)
from app.models.practice import ExamType
from app.models.study import (
    ExerciseType,
    GradingMode,
    MasteryStatus,
    Rating,
    StudyEventType,
    StudySessionItemStatus,
    StudySessionKind,
    StudySessionStatus,
    UserVocabularyState,
    VocabularyReviewLog,
    VocabularyStudySession,
    VocabularyStudySessionItem,
)
from app.models.vocabulary import (
    TranslationPhrase,
    TranslationPhraseSense,
    TranslationVocabulary,
    VocabularyItem,
    VocabularyItemExamType,
    VocabularyItemTopic,
    VocabularyItemType,
    VocabularyTopic,
)
from app.services.vocabulary_service import public_conditions

logger = logging.getLogger(__name__)

# 每种题型的默认 / 上下限题量
DEFAULT_COUNT = 20
MIN_COUNT = 5
MAX_COUNT = 50

# 干扰项个数（4 个选项中除正确答案外）
DISTRACTOR_COUNT = 3


class DrillStateError(Exception):
    """练习状态不允许当前操作（重复提交、会话已结束等）。"""


class DrillQuestionType(str):
    """练习题型（字符串代码，与模型 ExerciseType 取值对齐）。"""

    EN_TO_ZH = "en_to_zh"
    ZH_TO_EN = "zh_to_en"
    MEANING_CHOICE = "meaning_choice"
    COLLOCATION = "collocation"
    MIXED = "mixed"


# 可出题的四种具体题型（mixed 由它们随机组合）
CONCRETE_TYPES = (
    DrillQuestionType.EN_TO_ZH,
    DrillQuestionType.ZH_TO_EN,
    DrillQuestionType.MEANING_CHOICE,
    DrillQuestionType.COLLOCATION,
)


def _published_pool(db: Session) -> list[VocabularyItem]:
    """已发布词汇池（词 + 词组），按稳定顺序排列。"""
    stmt = (
        select(VocabularyItem)
        .where(*public_conditions())
        .options(
            selectinload(VocabularyItem.vocabulary).selectinload(TranslationVocabulary.senses),
            selectinload(VocabularyItem.phrase).selectinload(TranslationPhrase.senses),
            selectinload(VocabularyItem.examples),
        )
        .order_by(VocabularyItem.item_type, VocabularyItem.sort_order, VocabularyItem.id)
    )
    return list(db.scalars(stmt).all())


def _item_exam_types(db: Session, item_id: int) -> set[str]:
    rows = db.execute(
        select(VocabularyItemExamType.exam_type).where(
            VocabularyItemExamType.item_id == item_id
        )
    ).all()
    return {r[0].value for r in rows}


def _item_topics(db: Session, item_id: int) -> set[str]:
    rows = db.execute(
        select(VocabularyItemTopic.topic).where(VocabularyItemTopic.item_id == item_id)
    ).all()
    return {r[0].value for r in rows}


def _item_sense(item: VocabularyItem) -> dict | None:
    """取条目的第一条释义（词性 + 中文释义）。"""
    if item.item_type is VocabularyItemType.WORD:
        senses = item.vocabulary.senses if item.vocabulary else []
        if not senses:
            return None
        s = senses[0]
        return {"pos": s.part_of_speech.value if s.part_of_speech else None, "meaning": s.meaning_cn}
    senses = item.phrase.senses if item.phrase else []
    if not senses:
        return None
    s = senses[0]
    return {"pos": None, "meaning": s.meaning_cn}


def _item_display(item: VocabularyItem) -> str:
    if item.item_type is VocabularyItemType.WORD:
        return item.vocabulary.headword if item.vocabulary else ""
    return item.phrase.text if item.phrase else ""


def _item_phonetic(item: VocabularyItem) -> str | None:
    if item.item_type is VocabularyItemType.WORD and item.vocabulary:
        return item.vocabulary.phonetic_br
    return None


def _item_example(item: VocabularyItem) -> dict | None:
    if item.examples:
        e = item.examples[0]
        return {"en": e.english_text, "zh": e.chinese_text}
    return None


def _sense_meaning(item: VocabularyItem) -> str:
    sense = _item_sense(item)
    return sense["meaning"] if sense else ""


# ============================================================
# 题目生成：干扰项从真实词库采样
# ============================================================


def _sample_distractors(
    pool: list[VocabularyItem],
    *,
    correct_item: VocabularyItem,
    candidates: list[VocabularyItem],
    meaning_getter,
    rng: random.Random,
) -> list[dict]:
    """从候选词条中采样干扰项，返回 [{item_id, text, meaning}]。

    干扰项必须满足：与正确答案不是同一条、彼此不重复、释义不与正确项重复。
    凑不满 DISTRACTOR_COUNT 个就返回空列表（由调用方跳过该题，不硬凑）。
    """
    correct_meaning = meaning_getter(correct_item)
    # 过滤出「释义与正确项不同」的候选
    eligible = [
        c
        for c in candidates
        if c.id != correct_item.id and meaning_getter(c) != correct_meaning
    ]
    # 去重（按释义），保留每个释义第一条
    seen_meaning: set[str] = set()
    unique: list[VocabularyItem] = []
    for c in eligible:
        m = meaning_getter(c)
        if m in seen_meaning:
            continue
        seen_meaning.add(m)
        unique.append(c)

    if len(unique) < DISTRACTOR_COUNT:
        return []

    picked = rng.sample(unique, DISTRACTOR_COUNT)
    return [
        {"item_id": c.id, "text": _item_display(c), "meaning": meaning_getter(c)}
        for c in picked
    ]


def _build_en_to_zh(
    item: VocabularyItem, pool: list[VocabularyItem], rng: random.Random
) -> dict | None:
    """英译中：看到英文单词 / 词组，选正确中文释义。"""
    sense = _item_sense(item)
    if sense is None:
        return None
    # 干扰项来自同类型（词 / 词组）词条，避免「单词题目混入词组释义」这类明显无效选项
    candidates = [i for i in pool if i.item_type is item.item_type]
    distractors = _sample_distractors(
        pool,
        correct_item=item,
        candidates=candidates,
        meaning_getter=_sense_meaning,
        rng=rng,
    )
    if not distractors:
        return None
    options = [
        {"text": sense["meaning"], "correct": True},
        *[{"text": d["meaning"], "correct": False} for d in distractors],
    ]
    rng.shuffle(options)
    return {
        "type": DrillQuestionType.EN_TO_ZH,
        "prompt": _item_display(item),
        "prompt_phonetic": _item_phonetic(item),
        "prompt_hint": "选出正确的中文释义",
        "options": options,
        "answer": sense["meaning"],
        "explanation": sense["meaning"],
    }


def _build_zh_to_en(
    item: VocabularyItem, pool: list[VocabularyItem], rng: random.Random
) -> dict | None:
    """中译英：看到中文释义，选正确英文单词 / 词组。"""
    sense = _item_sense(item)
    if sense is None:
        return None
    candidates = [i for i in pool if i.item_type is item.item_type]
    distractors = _sample_distractors(
        pool,
        correct_item=item,
        candidates=candidates,
        meaning_getter=_sense_meaning,
        rng=rng,
    )
    if not distractors:
        return None
    options = [
        {"text": _item_display(item), "correct": True},
        *[{"text": d["text"], "correct": False} for d in distractors],
    ]
    rng.shuffle(options)
    return {
        "type": DrillQuestionType.ZH_TO_EN,
        "prompt": sense["meaning"],
        "prompt_phonetic": None,
        "prompt_hint": "选出对应的英文",
        "options": options,
        "answer": _item_display(item),
        "explanation": sense["meaning"],
    }


def _build_meaning_choice(
    item: VocabularyItem,
    pool: list[VocabularyItem],
    topic_map: dict[int, set[str]],
    rng: random.Random,
) -> dict | None:
    """词义辨析：给出英文单词，从相近释义中选出最准确的一项。

    只针对单词（词组的辨析意义弱，词组搭配由 collocation 题型负责）。
    干扰项优先从「同一主题」的词条里采样（保证释义相近、有辨析价值），
    同主题词条不足时回退到同类型词条，再不足则放弃该题。
    """
    if item.item_type is not VocabularyItemType.WORD:
        return None
    sense = _item_sense(item)
    if sense is None:
        return None
    candidates = [i for i in pool if i.item_type is VocabularyItemType.WORD and i.id != item.id]
    my_topics = topic_map.get(item.id, set())
    same_topic = [i for i in candidates if topic_map.get(i.id, set()) & my_topics]
    chosen_pool = same_topic if len(same_topic) >= DISTRACTOR_COUNT else candidates
    distractors = _sample_distractors(
        pool,
        correct_item=item,
        candidates=chosen_pool,
        meaning_getter=_sense_meaning,
        rng=rng,
    )
    if not distractors:
        return None
    options = [
        {"text": sense["meaning"], "correct": True},
        *[{"text": d["meaning"], "correct": False} for d in distractors],
    ]
    rng.shuffle(options)
    return {
        "type": DrillQuestionType.MEANING_CHOICE,
        "prompt": _item_display(item),
        "prompt_phonetic": _item_phonetic(item),
        "prompt_hint": "选出最准确的中文释义",
        "options": options,
        "answer": sense["meaning"],
        "explanation": sense["meaning"],
    }


def _build_collocation(
    item: VocabularyItem, pool: list[VocabularyItem], rng: random.Random
) -> dict | None:
    """词组搭配：看到中文释义，选出正确的英文词组。"""
    if item.item_type is not VocabularyItemType.PHRASE:
        return None
    sense = _item_sense(item)
    if sense is None:
        return None
    candidates = [i for i in pool if i.item_type is VocabularyItemType.PHRASE]
    distractors = _sample_distractors(
        pool,
        correct_item=item,
        candidates=candidates,
        meaning_getter=_sense_meaning,
        rng=rng,
    )
    if not distractors:
        return None
    options = [
        {"text": _item_display(item), "correct": True},
        *[{"text": d["text"], "correct": False} for d in distractors],
    ]
    rng.shuffle(options)
    return {
        "type": DrillQuestionType.COLLOCATION,
        "prompt": sense["meaning"],
        "prompt_phonetic": None,
        "prompt_hint": "选出正确的英文搭配",
        "options": options,
        "answer": _item_display(item),
        "explanation": sense["meaning"],
    }


def _build_question(
    item: VocabularyItem,
    pool: list[VocabularyItem],
    topic_map: dict[int, set[str]],
    qtype: str,
    rng: random.Random,
) -> dict | None:
    """按题型为指定词条生成一道题，失败（干扰项不足）返回 None。"""
    if qtype == DrillQuestionType.EN_TO_ZH:
        return _build_en_to_zh(item, pool, rng)
    if qtype == DrillQuestionType.ZH_TO_EN:
        return _build_zh_to_en(item, pool, rng)
    if qtype == DrillQuestionType.MEANING_CHOICE:
        return _build_meaning_choice(item, pool, topic_map, rng)
    if qtype == DrillQuestionType.COLLOCATION:
        return _build_collocation(item, pool, rng)
    return None


def _resolve_scope(db: Session, scope: dict | None) -> dict:
    """把请求里的范围描述规范化为内部筛选键。"""
    return scope or {}


def _apply_scope(
    db: Session, pool: list[VocabularyItem], scope: dict | None
) -> list[VocabularyItem]:
    """按范围（考试级别 / 主题 / 词或词组）过滤词库池。"""
    if not scope:
        return pool
    exam_type = scope.get("exam_type")
    topic = scope.get("topic")
    item_type = scope.get("item_type")
    result = pool
    if exam_type:
        result = [i for i in result if exam_type in _item_exam_types(db, i.id)]
    if topic:
        result = [i for i in result if topic in _item_topics(db, i.id)]
    if item_type:
        result = [i for i in result if i.item_type.value == item_type]
    return result


def _apply_special_scope(
    db: Session, pool: list[VocabularyItem], *, user_key: str, special: str | None
) -> list[VocabularyItem]:
    """错词 / 到期复习专项：按用户状态过滤。"""
    if special == "wrong":
        # 错词本里的词（wrong_count > 0）
        states = db.execute(
            select(UserVocabularyState).where(
                UserVocabularyState.user_key == user_key,
                UserVocabularyState.wrong_count > 0,
            )
        ).scalars().all()
        wrong_ids = {s.item_id for s in states}
        return [i for i in pool if i.id in wrong_ids]
    if special == "due":
        # 到期复习（非 new 且 due_at 已到）
        today = today_str()
        states = db.execute(
            select(UserVocabularyState).where(
                UserVocabularyState.user_key == user_key,
            )
        ).scalars().all()
        due_ids = {
            s.item_id
            for s in states
            if s.status is not MasteryStatus.NEW and due_before_tomorrow(s.due_at, today=today)
        }
        return [i for i in pool if i.id in due_ids]
    return pool


# ============================================================
# 创建练习会话
# ============================================================


def start_drill(
    db: Session,
    *,
    user_key: str,
    mode: str,
    scope: dict | None,
    special: str | None,
    count: int,
    only_type: str | None,
    seed: int | None,
    item_ids: list[int] | None = None,
) -> dict:
    """创建一次专项练习会话，生成全部题目快照。

    `item_ids` 用于「本次错题精确重练」：只对指定词条出题，不混入其它词汇，
    且这些词条必须仍处于已发布状态（草稿 / 下架 / 退回会被排除）。

    返回 {session_id, total, questions, skipped}，其中 questions 是按 position
    排序的题面列表，skipped 是因干扰项不足而被跳过的词条 id 列表。
    """
    # 校验题型：mixed 之外的题型必须是具体题型之一
    if mode not in (DrillQuestionType.MIXED, *CONCRETE_TYPES):
        raise DrillStateError(f"未知练习模式：{mode}")

    # 干扰项词库池：全库已发布（含 scope 过滤），与题目主体解耦。
    # 这样「本次错题精确重练」只限定题目主体，干扰项仍从真实词库广泛采样，
    # 不会因为组卷范围缩小到几个词而凑不满 4 个有效选项。
    distractor_pool = _published_pool(db)
    distractor_pool = _apply_scope(db, distractor_pool, scope)

    # 题目主体池：受 special / only_type / item_ids 限定
    pool = list(distractor_pool)
    pool = _apply_special_scope(db, pool, user_key=user_key, special=special)

    if only_type:
        pool = [i for i in pool if i.item_type.value == only_type]

    if item_ids is not None:
        # 精确组卷：只保留指定的词条（且必须已发布）。保持请求顺序。
        wanted = set(item_ids)
        pool = [i for i in pool if i.id in wanted]
        by_id = {i.id: i for i in pool}
        pool = [by_id[i] for i in item_ids if i in by_id]

    if not pool:
        raise DrillStateError("当前范围内没有可练习的已发布词汇")

    # 预取主题映射，供 meaning_choice 干扰项同主题采样（用干扰项池，覆盖更全）
    topic_map = {i.id: _item_topics(db, i.id) for i in distractor_pool}

    rng = random.Random(seed)

    # 决定每道题的题型
    def pick_type() -> str:
        if mode == DrillQuestionType.MIXED:
            return rng.choice(CONCRETE_TYPES)
        return mode

    # 打乱词条顺序后逐个出题，直到凑满 count 题或词条耗尽
    shuffled = list(pool)
    rng.shuffle(shuffled)

    session = VocabularyStudySession(
        user_key=user_key,
        kind=StudySessionKind.DRILL,
        exercise_type=None,
        scope={"mode": mode, **(scope or {}), "special": special, "only_type": only_type},
        study_date=today_str(),
        status=StudySessionStatus.IN_PROGRESS,
        algorithm_version=ALGORITHM_VERSION,
    )

    position = 0
    generated: list[dict] = []
    # 每道题记录 (item_id, 题型)，用于回填 session item
    item_plan: list[tuple[int, str]] = []
    used_items: set[int] = set()
    skipped: list[int] = []

    for item in shuffled:
        if position >= count:
            break
        # 同一个词条在一次练习里最多出一道题，避免重复
        if item.id in used_items:
            continue
        qtype = pick_type()
        question = _build_question(item, distractor_pool, topic_map, qtype, rng)
        if question is None:
            # 干扰项不足，跳过，不生成不合格题目
            skipped.append(item.id)
            continue
        question["position"] = position
        generated.append(question)
        item_plan.append((item.id, qtype))
        used_items.add(item.id)
        position += 1

    if not generated:
        db.rollback()
        raise DrillStateError("当前范围内无法生成足够干扰项的有效题目")

    # 落库：session + 每个 session item（payload 存题面快照）
    for pos, (item_id, qtype) in enumerate(item_plan):
        question = generated[pos]
        session.items.append(
            VocabularyStudySessionItem(
                position=pos,
                item_id=item_id,
                exercise_type=ExerciseType(qtype),
                attempt_no=1,
                status=StudySessionItemStatus.PENDING,
                payload={
                    "type": question["type"],
                    "prompt": question["prompt"],
                    "prompt_phonetic": question["prompt_phonetic"],
                    "prompt_hint": question["prompt_hint"],
                    "options": question["options"],
                    "answer": question["answer"],
                    "explanation": question["explanation"],
                },
            )
        )
    db.add(session)
    db.commit()

    questions = [
        {
            "session_item_id": sitem.id,
            "position": sitem.position + 1,
            "item_id": sitem.item_id,
            "type": sitem.payload["type"],
            "prompt": sitem.payload["prompt"],
            "prompt_phonetic": sitem.payload["prompt_phonetic"],
            "prompt_hint": sitem.payload["prompt_hint"],
            "options": sitem.payload["options"],
        }
        for sitem in sorted(session.items, key=lambda x: x.position)
    ]

    return {
        "session_id": session.id,
        "total": len(session.items),
        "questions": questions,
        "skipped": skipped,
    }


def _get_session(db: Session, *, session_id: int, user_key: str) -> VocabularyStudySession | None:
    return db.scalar(
        select(VocabularyStudySession)
        .where(
            VocabularyStudySession.id == session_id,
            VocabularyStudySession.user_key == user_key,
        )
        .options(selectinload(VocabularyStudySession.items))
    )


def get_drill_session(db: Session, *, session_id: int, user_key: str) -> dict | None:
    """读取一次练习会话（含全部题目与已答状态）。"""
    session = _get_session(db, session_id=session_id, user_key=user_key)
    if session is None:
        return None
    items = sorted(session.items, key=lambda x: x.position)
    questions = []
    for sitem in items:
        payload = sitem.payload or {}
        questions.append(
            {
                "session_item_id": sitem.id,
                "position": sitem.position + 1,
                "item_id": sitem.item_id,
                "type": payload.get("type"),
                "prompt": payload.get("prompt"),
                "prompt_phonetic": payload.get("prompt_phonetic"),
                "prompt_hint": payload.get("prompt_hint"),
                "options": payload.get("options"),
                "status": sitem.status.value,
            }
        )
    return {
        "session_id": session.id,
        "status": session.status.value,
        "total": len(items),
        "questions": questions,
    }


def submit_drill_answer(
    db: Session,
    *,
    session_id: int,
    user_key: str,
    session_item_id: int,
    client_event_id: str,
    chosen: str,
    response_ms: int | None,
) -> dict:
    """提交一题答案：判定对错、写复习日志、应用复习算法、幂等去重。"""
    session = _get_session(db, session_id=session_id, user_key=user_key)
    if session is None:
        raise DrillStateError("练习会话不存在")

    # 幂等：同一事件已处理过，直接返回第一次结果
    existing = db.scalar(
        select(VocabularyReviewLog).where(
            VocabularyReviewLog.user_key == user_key,
            VocabularyReviewLog.client_event_id == client_event_id,
        )
    )
    if existing is not None:
        return _replay_answer(db, session, existing)

    sitem = next((i for i in session.items if i.id == session_item_id), None)
    if sitem is None:
        raise DrillStateError("该题不属于当前练习会话")
    if sitem.status is StudySessionItemStatus.ANSWERED:
        raise DrillStateError("该题已作答，不可重复修改")

    payload = sitem.payload or {}
    correct_answer = payload.get("answer")
    options = payload.get("options") or []
    valid_texts = {o.get("text") for o in options}
    if chosen not in valid_texts:
        raise DrillStateError("所选答案不在本题选项中")

    is_correct = chosen == correct_answer
    now = datetime.now(UTC)
    today = today_str(now)

    # 取或建状态行
    state = db.scalar(
        select(UserVocabularyState).where(
            UserVocabularyState.user_key == user_key,
            UserVocabularyState.item_id == sitem.item_id,
        )
    )
    is_new = state is None or state.status is MasteryStatus.NEW
    if state is None:
        state = UserVocabularyState(
            user_key=user_key,
            item_id=sitem.item_id,
            status=MasteryStatus.NEW,
            step=0,
            interval_days=0,
            due_at=now,
            repetitions=0,
            correct_count=0,
            lapse_count=0,
            consecutive_correct=0,
            wrong_count=0,
            first_seen_at=now,
            algorithm_version=ALGORITHM_VERSION,
        )
        db.add(state)
        db.flush()

    step_before = state.step
    rating = Rating.KNOWN if is_correct else Rating.FORGOT

    outcome = apply_rating(
        rating=rating,
        step=state.step,
        status=state.status,
        consecutive_correct=state.consecutive_correct,
        last_advanced_on=state.last_advanced_on,
        mastered_at=state.mastered_at,
        mastery_source=state.mastery_source.value if state.mastery_source else None,
        today=today,
        now=now,
    )

    state.step = outcome.step
    state.status = outcome.status
    state.interval_days = outcome.interval_days
    state.due_at = outcome.due_at
    state.repetitions += outcome.repetitions_delta
    state.correct_count += outcome.correct_delta
    state.lapse_count += outcome.lapse_delta
    state.consecutive_correct = outcome.consecutive_correct
    state.last_advanced_on = outcome.last_advanced_on
    state.last_reviewed_at = now
    state.algorithm_version = ALGORITHM_VERSION

    # 错词本：答错（forgot）才记错；专项练习对「新词」也记错（与背诵不同：
    # 背诵时新词自评「不认识」不记错，专项练习是客观答错，应记）
    if not is_correct:
        state.wrong_count += 1
        state.last_wrong_at = now
    if outcome.mastered_at is not None:
        state.mastered_at = outcome.mastered_at
        state.mastery_source = "algorithm"
    if outcome.status is MasteryStatus.MASTERED and state.wrong_count:
        state.wrong_count = 0

    # 写日志（自动判分）
    log = VocabularyReviewLog(
        user_key=user_key,
        item_id=sitem.item_id,
        session_item_id=sitem.id,
        event_type=StudyEventType.ANSWER,
        exercise_type=sitem.exercise_type,
        grading_mode=GradingMode.AUTO,
        rating=rating,
        is_correct=is_correct,
        user_answer=chosen,
        response_ms=response_ms,
        step_before=step_before,
        step_after=state.step,
        algorithm_version=ALGORITHM_VERSION,
        client_event_id=client_event_id,
        created_at=now,
    )
    db.add(log)

    # 标记已答
    sitem.status = StudySessionItemStatus.ANSWERED
    sitem.answered_at = now
    sitem.payload = {**payload, "user_answer": chosen, "correct": is_correct}
    db.flush()

    progress = _progress(session)
    finished = progress["answered"] >= progress["total"]
    if finished:
        session.status = StudySessionStatus.COMPLETED
        session.finished_at = now

    db.commit()

    return {
        "is_correct": is_correct,
        "correct_answer": correct_answer,
        "explanation": payload.get("explanation"),
        "progress": progress,
        "finished": finished,
        "result": _build_result(db, session) if finished else None,
    }


def _replay_answer(
    db: Session, session: VocabularyStudySession, log: VocabularyReviewLog
) -> dict:
    """幂等重放：返回第一次作答的结果。"""
    sitem = next((i for i in session.items if i.id == log.session_item_id), None)
    payload = (sitem.payload if sitem else None) or {}
    progress = _progress(session)
    finished = progress["answered"] >= progress["total"]
    return {
        "is_correct": bool(log.is_correct),
        "correct_answer": payload.get("answer"),
        "explanation": payload.get("explanation"),
        "progress": progress,
        "finished": finished,
        "result": _build_result(db, session) if finished else None,
    }


def _progress(session: VocabularyStudySession) -> dict:
    items = session.items
    answered = sum(1 for i in items if i.status is StudySessionItemStatus.ANSWERED)
    correct = sum(
        1 for i in items if i.status is StudySessionItemStatus.ANSWERED and (i.payload or {}).get("correct")
    )
    return {"answered": answered, "total": len(items), "correct": correct}


def _build_result(db: Session, session: VocabularyStudySession) -> dict:
    """练习结果：题量 / 正确 / 错误 / 正确率 / 主题 / 错词列表 / 建议复习。"""
    items = sorted(session.items, key=lambda x: x.position)
    total = len(items)
    correct = sum(1 for i in items if (i.payload or {}).get("correct"))
    wrong = total - correct
    accuracy = round(correct / total * 100) if total else 0

    # 本次涉及主题（去重，保持稳定顺序）
    topics: list[str] = []
    for i in items:
        for t in sorted(_item_topics(db, i.item_id)):
            if t not in topics:
                topics.append(t)

    # 错误词汇列表（展示文本取真实词头/词组，词条下架也不影响历史结果）
    wrong_items = [
        {
            "item_id": i.item_id,
            "text": _display_text_for_item(db, i.item_id),
            "user_answer": (i.payload or {}).get("user_answer"),
            "correct_answer": (i.payload or {}).get("answer"),
        }
        for i in items
        if (i.payload or {}).get("correct") is False
    ]

    # 建议复习：错题本身 + 到期复习的词（去重）
    recommend: list[dict] = []
    seen_rec: set[int] = set()
    for i in items:
        if (i.payload or {}).get("correct") is False:
            if i.item_id not in seen_rec:
                seen_rec.add(i.item_id)
                recommend.append(
                    {"item_id": i.item_id, "text": _display_text_for_item(db, i.item_id)}
                )
    # 到期复习的词也纳入建议
    today = today_str()
    states = db.execute(
        select(UserVocabularyState).where(
            UserVocabularyState.user_key == session.user_key,
        )
    ).scalars().all()
    for s in states:
        if s.item_id in seen_rec:
            continue
        if s.status is not MasteryStatus.NEW and due_before_tomorrow(s.due_at, today=today):
            item = _load_item(db, s.item_id)
            if item is not None:
                seen_rec.add(s.item_id)
                recommend.append({"item_id": s.item_id, "text": _item_display(item)})

    return {
        "total": total,
        "correct": correct,
        "wrong": wrong,
        "accuracy": accuracy,
        "topics": topics,
        "wrong_items": wrong_items,
        "recommend_review": recommend,
        "study_date": session.study_date,
    }


def _load_item(db: Session, item_id: int) -> VocabularyItem | None:
    return db.scalar(
        select(VocabularyItem)
        .where(VocabularyItem.id == item_id, *public_conditions())
        .options(
            selectinload(VocabularyItem.vocabulary).selectinload(TranslationVocabulary.senses),
            selectinload(VocabularyItem.phrase).selectinload(TranslationPhrase.senses),
            selectinload(VocabularyItem.examples),
        )
    )


def _display_text_for_item(db: Session, item_id: int) -> str:
    """返回词条的真实词头 / 词组文本（不依赖发布状态，历史结果也能显示）。"""
    item = db.scalar(select(VocabularyItem).where(VocabularyItem.id == item_id))
    if item is None:
        return ""
    if item.item_type is VocabularyItemType.WORD:
        vocab = db.scalar(
            select(TranslationVocabulary).where(TranslationVocabulary.id == item_id)
        )
        return vocab.headword if vocab else ""
    phrase = db.scalar(select(TranslationPhrase).where(TranslationPhrase.id == item_id))
    return phrase.text if phrase else ""


def get_drill_result(db: Session, *, session_id: int, user_key: str) -> dict | None:
    """读取一次练习的结果（仅已完成）。"""
    session = _get_session(db, session_id=session_id, user_key=user_key)
    if session is None:
        return None
    if session.status is not StudySessionStatus.COMPLETED:
        return None
    return _build_result(db, session)


def get_drill_wrong_item_ids(db: Session, *, session_id: int, user_key: str) -> list[int]:
    """取一次已完成练习中「实际答错」的词条 id 列表（去重、按题目顺序）。

    只统计真正答错的题（payload.correct is False），供「重新练习本次错题」精确组卷。
    会话不存在、不属于该用户、或尚未完成时返回空列表。
    """
    session = _get_session(db, session_id=session_id, user_key=user_key)
    if session is None or session.status is not StudySessionStatus.COMPLETED:
        return []
    items = sorted(session.items, key=lambda x: x.position)
    wrong_ids: list[int] = []
    seen: set[int] = set()
    for i in items:
        if (i.payload or {}).get("correct") is False and i.item_id not in seen:
            seen.add(i.item_id)
            wrong_ids.append(i.item_id)
    return wrong_ids


def list_drill_history(
    db: Session, *, user_key: str, page: int, page_size: int
) -> tuple[list[dict], int]:
    """历史练习记录（仅 kind=drill）。"""
    from sqlalchemy import func

    total = int(
        db.scalar(
            select(func.count())
            .select_from(VocabularyStudySession)
            .where(
                VocabularyStudySession.user_key == user_key,
                VocabularyStudySession.kind == StudySessionKind.DRILL,
            )
        )
        or 0
    )
    sessions = db.execute(
        select(VocabularyStudySession)
        .where(
            VocabularyStudySession.user_key == user_key,
            VocabularyStudySession.kind == StudySessionKind.DRILL,
        )
        .order_by(VocabularyStudySession.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().all()

    items = []
    for s in sessions:
        progress = _progress(s)
        items.append(
            {
                "id": s.id,
                "status": s.status.value,
                "study_date": s.study_date,
                "mode": (s.scope or {}).get("mode", "mixed"),
                "total": progress["total"],
                "answered": progress["answered"],
                "correct": progress["correct"],
                "finished_at": s.finished_at,
                "created_at": s.created_at,
            }
        )
    return items, total
