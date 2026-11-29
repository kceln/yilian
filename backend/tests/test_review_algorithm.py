"""间隔复习算法单元测试（阶段十）。

直接测 `app.core.review` 的纯函数，覆盖 design 5.2 / 5.3 的完整状态转换表：
三种评分、间隔档位、同日重复、跨日复习、已掌握门槛、重新学习、时区计算。
"""

from __future__ import annotations

from datetime import UTC, datetime

from app.core.review import (
    ALGORITHM_VERSION,
    INTERVALS,
    apply_rating,
    due_at_for,
    due_before_tomorrow,
    interval_days,
    today_str,
)
from app.models.study import MasteryStatus, Rating

TODAY = "2026-11-27"
NOW = datetime(2026, 11, 27, 12, 0, 0, tzinfo=UTC)


def _base(**overrides):
    params = dict(
        step=0,
        status=MasteryStatus.NEW,
        consecutive_correct=0,
        last_advanced_on=None,
        mastered_at=None,
        mastery_source=None,
        today=TODAY,
        now=NOW,
    )
    params.update(overrides)
    return params


# ============================================================
# 档位与时间
# ============================================================

def test_interval_ladder() -> None:
    assert INTERVALS == (0, 1, 3, 7, 15, 30)
    assert [interval_days(i) for i in range(6)] == [0, 1, 3, 7, 15, 30]


def test_due_at_is_local_midnight_plus_days() -> None:
    # 2026-11-27 + 1 天 = 2026-11-28 00:00（上海），即 2026-11-27 16:00 UTC
    due = due_at_for(TODAY, 1)
    assert due == datetime(2026, 11, 27, 16, 0, 0, tzinfo=UTC)


def test_today_str_uses_shanghai() -> None:
    # 上海 11-28 01:00 == UTC 11-27 17:00
    assert today_str(datetime(2026, 11, 27, 17, 0, 0, tzinfo=UTC)) == "2026-11-28"


# ============================================================
# 认识（known）
# ============================================================

def test_known_new_word_advances_to_step1_learning() -> None:
    out = apply_rating(rating=Rating.KNOWN, **_base())
    assert out.step == 1
    assert out.status is MasteryStatus.LEARNING
    assert out.consecutive_correct == 1
    assert out.advanced is True


def test_known_same_day_no_double_advance() -> None:
    out = apply_rating(
        rating=Rating.KNOWN,
        **_base(step=1, status=MasteryStatus.LEARNING, consecutive_correct=1,
                last_advanced_on=TODAY),
    )
    assert out.step == 1  # 不推进
    assert out.consecutive_correct == 2
    assert out.advanced is False


def test_known_next_day_advances() -> None:
    out = apply_rating(
        rating=Rating.KNOWN,
        **_base(step=1, status=MasteryStatus.LEARNING, consecutive_correct=1,
                last_advanced_on="2026-11-26"),
    )
    assert out.step == 2
    assert out.advanced is True


def test_familiar_requires_step4_and_two_consecutive() -> None:
    # 到第 4 档但连续答对只有 1 → 仍是 learning
    out = apply_rating(
        rating=Rating.KNOWN,
        **_base(step=3, status=MasteryStatus.LEARNING, consecutive_correct=0,
                last_advanced_on="2026-11-26"),
    )
    assert out.step == 4
    assert out.consecutive_correct == 1
    assert out.status is MasteryStatus.LEARNING  # 连续答对 1 不够


def test_familiar_reached_at_step4_with_two_consecutive() -> None:
    out = apply_rating(
        rating=Rating.KNOWN,
        **_base(step=3, status=MasteryStatus.LEARNING, consecutive_correct=1,
                last_advanced_on="2026-11-26"),
    )
    assert out.step == 4
    assert out.consecutive_correct == 2
    assert out.status is MasteryStatus.FAMILIAR


def test_mastered_requires_step5_and_different_day() -> None:
    # 到达第 5 档当天（同日）→ 保持 familiar，不判掌握
    out = apply_rating(
        rating=Rating.KNOWN,
        **_base(step=4, status=MasteryStatus.FAMILIAR, consecutive_correct=2,
                last_advanced_on="2026-11-26"),
    )
    assert out.step == 5
    assert out.status is MasteryStatus.FAMILIAR  # 同日，还不是 mastered


def test_mastered_at_step5_different_day() -> None:
    out = apply_rating(
        rating=Rating.KNOWN,
        **_base(step=5, status=MasteryStatus.FAMILIAR, consecutive_correct=3,
                last_advanced_on="2026-11-26"),
    )
    assert out.step == 5
    assert out.status is MasteryStatus.MASTERED
    assert out.mastered_at == NOW
    assert out.mastery_source == "algorithm"


# ============================================================
# 模糊（fuzzy）
# ============================================================

def test_fuzzy_keeps_step_and_status() -> None:
    out = apply_rating(
        rating=Rating.FUZZY,
        **_base(step=3, status=MasteryStatus.FAMILIAR, consecutive_correct=2,
                last_advanced_on="2026-11-26"),
    )
    assert out.step == 3
    assert out.status is MasteryStatus.FAMILIAR
    assert out.advanced is False


def test_fuzzy_clears_consecutive_correct() -> None:
    # 模糊：只清零连续答对次数，不推进、不降低档位
    out = apply_rating(
        rating=Rating.FUZZY,
        **_base(step=3, status=MasteryStatus.FAMILIAR, consecutive_correct=2),
    )
    assert out.step == 3
    assert out.status is MasteryStatus.FAMILIAR
    assert out.consecutive_correct == 0
    assert out.correct_delta == 0
    assert out.lapse_delta == 0


def test_fuzzy_does_not_reset_last_advanced_on() -> None:
    # 模糊不得重置 last_advanced_on（不能靠它绕过同日只推进一次的规则）
    out = apply_rating(
        rating=Rating.FUZZY,
        **_base(step=3, status=MasteryStatus.LEARNING, consecutive_correct=1,
                last_advanced_on=TODAY),
    )
    assert out.last_advanced_on == TODAY  # 保持原值，不重置


def test_fuzzy_keeps_same_day_guard_intact() -> None:
    # 关键不变量：同一天先推进过一次（last_advanced_on=today），随后回答「模糊」，
    # 再回答「认识」也不得再次推进档位——模糊不能清除「今天已推进」的记录。
    out_fuzzy = apply_rating(
        rating=Rating.FUZZY,
        **_base(step=1, status=MasteryStatus.LEARNING, consecutive_correct=1,
                last_advanced_on=TODAY),
    )
    assert out_fuzzy.last_advanced_on == TODAY
    out_known = apply_rating(
        rating=Rating.KNOWN,
        step=out_fuzzy.step,
        status=out_fuzzy.status,
        consecutive_correct=out_fuzzy.consecutive_correct,
        last_advanced_on=out_fuzzy.last_advanced_on,
        mastered_at=None,
        mastery_source=None,
        today=TODAY,
        now=NOW,
    )
    assert out_known.step == 1  # 同日，不推进
    assert out_known.advanced is False


def test_fuzzy_mastered_stays_mastered() -> None:
    out = apply_rating(
        rating=Rating.FUZZY,
        **_base(step=5, status=MasteryStatus.MASTERED, consecutive_correct=5,
                mastered_at=NOW, mastery_source="algorithm"),
    )
    assert out.status is MasteryStatus.MASTERED
    assert out.step == 5
    assert out.consecutive_correct == 0  # 模糊清零连续答对


# ============================================================
# 不认识（forgot）
# ============================================================

def test_forgot_from_high_step_drops_to_2() -> None:
    out = apply_rating(
        rating=Rating.FORGOT,
        **_base(step=4, status=MasteryStatus.FAMILIAR, consecutive_correct=2),
    )
    assert out.step == 2
    assert out.consecutive_correct == 0
    assert out.lapse_delta == 1


def test_forgot_from_mid_step_drops_to_1() -> None:
    out = apply_rating(rating=Rating.FORGOT, **_base(step=3, status=MasteryStatus.LEARNING))
    assert out.step == 1


def test_forgot_from_low_step_stays_0() -> None:
    out = apply_rating(rating=Rating.FORGOT, **_base(step=0, status=MasteryStatus.LEARNING))
    assert out.step == 0


def test_forgot_mastered_drops_to_learning_step1() -> None:
    out = apply_rating(
        rating=Rating.FORGOT,
        **_base(step=5, status=MasteryStatus.MASTERED, mastered_at=NOW,
                mastery_source="algorithm"),
    )
    assert out.step == 1
    assert out.status is MasteryStatus.LEARNING
    assert out.mastered_at is None


# ============================================================
# 到期判断
# ============================================================

def test_due_before_tomorrow() -> None:
    # 今天到期（0 天档，due_at = 今天 00:00 上海）早于明天 00:00
    due_today = due_at_for(TODAY, 0)
    assert due_before_tomorrow(due_today, today=TODAY) is True
    # 明天到期（1 天档）不早于明天 00:00
    due_tomorrow = due_at_for(TODAY, 1)
    assert due_before_tomorrow(due_tomorrow, today=TODAY) is False


def test_due_before_tomorrow_naive_datetime() -> None:
    """SQLite 存储的是 naive datetime（按 UTC 语义），不能与 aware 比较报错。"""
    from datetime import UTC

    # naive（UTC 语义）今天到期
    due_today_naive = due_at_for(TODAY, 0).replace(tzinfo=None)
    assert due_before_tomorrow(due_today_naive, today=TODAY) is True
    # naive（UTC 语义）明天到期
    due_tomorrow_naive = due_at_for(TODAY, 1).replace(tzinfo=None)
    assert due_before_tomorrow(due_tomorrow_naive, today=TODAY) is False
    # aware（UTC）同样正确
    due_tomorrow_aware = due_at_for(TODAY, 1)
    assert due_before_tomorrow(due_tomorrow_aware, today=TODAY) is False


def test_algorithm_version_stable() -> None:
    assert ALGORITHM_VERSION == "ladder-1"
