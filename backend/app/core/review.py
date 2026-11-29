"""间隔复习算法（第七阶段设计，严格落地）。

这一层只做「纯函数」的档位与时间运算，不碰数据库：
- 输入是一条学习状态（档位 / 状态 / 连续答对 / 上次推进日期）与一次评分；
- 输出新的档位、掌握状态、下次复习时间、计数变化。

所有时间一律用 UTC 的 aware datetime 存储与比较；「今天」按 `Asia/Shanghai`
的日历日计算。下次复习时间 = 答题当天 + 间隔天数 的 00:00（上海时间），
再转成 UTC 存储，因此「1 天」永远是「明天」，不会因为晚上背就变成明晚到期。

算法版本号必须随间隔档位或规则变更而递增；每行学习状态与复习日志都记录它，
改动后可通过重放脚本按新规则重算历史进度。
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.models.study import MasteryStatus, Rating

# 时区：可被环境变量覆盖，但算法版本号绑定的是这套规则本身
APP_TIMEZONE = "Asia/Shanghai"
TIMEZONE = ZoneInfo(APP_TIMEZONE)

# 间隔档位（天），编号 0–5
INTERVALS: tuple[int, ...] = (0, 1, 3, 7, 15, 30)

# 算法版本号。改间隔档位或状态转换规则时必须递增。
ALGORITHM_VERSION = "ladder-1"

# 掌握状态与「最近表现 + 档位」的硬门槛
FAMILIAR_STEP = 4  # 基本掌握：达到第 4 档（15 天）且连续答对 >= 2
FAMILIAR_MIN_CONSECUTIVE = 2
MASTERED_STEP = 5  # 已掌握：达到第 5 档（30 天）且不同日期再答对


def interval_days(step: int) -> int:
    """档位 → 间隔天数，越界档位钳制到合法区间。"""
    idx = max(0, min(step, len(INTERVALS) - 1))
    return INTERVALS[idx]


def today_str(now: datetime | None = None) -> str:
    """当地（上海）日历日字符串，如 ``2026-11-27``。"""
    moment = now if now is not None else datetime.now(UTC)
    return moment.astimezone(TIMEZONE).date().isoformat()


def _local_midnight(day: str) -> datetime:
    """把当地日期字符串转成当天的 00:00（上海时间），再转 UTC。"""
    year, month, day = (int(part) for part in day.split("-"))
    local = datetime(year, month, day, 0, 0, 0, tzinfo=TIMEZONE)
    return local.astimezone(UTC)


def due_at_for(day: str, days: int) -> datetime:
    """下次复习时间：`day`（当地日期）+ `days` 天的 00:00，转 UTC。"""
    year, month, day = (int(part) for part in day.split("-"))
    target = datetime(year, month, day, 0, 0, 0, tzinfo=TIMEZONE) + timedelta(days=days)
    return target.astimezone(UTC)


def _is_new_day(last_advanced_on: str | None, today: str) -> bool:
    """上次推进档位是否早于今天（跨日则允许再次推进）。"""
    if last_advanced_on is None:
        return True
    return last_advanced_on < today


@dataclass(frozen=True)
class ReviewOutcome:
    """一次评分后，状态行需要落到的新值。调用方据此更新数据库。"""

    step: int
    status: MasteryStatus
    due_at: datetime
    interval_days: int
    repetitions_delta: int
    correct_delta: int
    lapse_delta: int
    consecutive_correct: int
    last_advanced_on: str | None
    mastered_at: datetime | None
    mastery_source: str | None
    relearned: bool
    # 是否推进了档位（用于日志 step_before/step_after 与幂等判断）
    advanced: bool


def apply_rating(
    *,
    rating: Rating,
    step: int,
    status: MasteryStatus,
    consecutive_correct: int,
    last_advanced_on: str | None,
    mastered_at: datetime | None,
    mastery_source: str | None,
    today: str,
    now: datetime,
) -> ReviewOutcome:
    """按一次自评更新学习状态，完整实现 design 5.2 的状态转换表。

    `rating` 三种：forgot 不认识 / fuzzy 模糊 / known 认识。
    返回值只描述「变化」，不持久化；由 service 层落库。
    """
    is_mastered = status is MasteryStatus.MASTERED

    if rating is Rating.FORGOT:
        # 不认识：降低间隔；mastered 降回 learning 回到 1 档
        if is_mastered:
            new_step = 1
            new_status = MasteryStatus.LEARNING
        elif step >= 4:
            new_step = 2
            new_status = status
        elif step >= 2:
            new_step = 1
            new_status = status
        else:
            new_step = 0
            new_status = status

        days = interval_days(new_step)
        return ReviewOutcome(
            step=new_step,
            status=new_status,
            due_at=due_at_for(today, days),
            interval_days=days,
            repetitions_delta=1,
            correct_delta=0,
            lapse_delta=1,
            consecutive_correct=0,
            last_advanced_on=last_advanced_on,
            mastered_at=None if is_mastered else mastered_at,
            mastery_source=None if is_mastered else mastery_source,
            relearned=False,
            advanced=False,
        )

    if rating is Rating.FUZZY:
        # 模糊：不降级、不推进档位，只清零连续答对次数并按当前档位重排复习时间。
        # last_advanced_on 只记录「档位实际推进」的日期，模糊不推进档位，故保持原值，
        # 不得通过重置它来绕过「同一天只能推进一次」的规则。
        days = interval_days(step)
        return ReviewOutcome(
            step=step,
            status=status,
            due_at=due_at_for(today, days),
            interval_days=days,
            repetitions_delta=1,
            correct_delta=0,
            lapse_delta=0,
            consecutive_correct=0,
            last_advanced_on=last_advanced_on,
            mastered_at=mastered_at,
            mastery_source=mastery_source,
            relearned=False,
            advanced=False,
        )

    # rating is Rating.KNOWN —— 认识
    new_day = _is_new_day(last_advanced_on, today)

    if step >= MASTERED_STEP:
        # 已到第 5 档：不同日期再答对才判掌握；同日不推进
        if new_day:
            # 达到第 5 档且不同日期再答对 → mastered
            return ReviewOutcome(
                step=MASTERED_STEP,
                status=MasteryStatus.MASTERED,
                due_at=due_at_for(today, interval_days(MASTERED_STEP)),
                interval_days=interval_days(MASTERED_STEP),
                repetitions_delta=1,
                correct_delta=1,
                lapse_delta=0,
                consecutive_correct=consecutive_correct + 1,
                last_advanced_on=today,
                mastered_at=now,
                mastery_source="algorithm",
                relearned=False,
                advanced=False,  # 档位不变（仍在第 5 档）
            )
        # 同日：保持 familiar，不推进
        return ReviewOutcome(
            step=MASTERED_STEP,
            status=MasteryStatus.FAMILIAR,
            due_at=due_at_for(today, interval_days(MASTERED_STEP)),
            interval_days=interval_days(MASTERED_STEP),
            repetitions_delta=1,
            correct_delta=1,
            lapse_delta=0,
            consecutive_correct=consecutive_correct + 1,
            last_advanced_on=last_advanced_on,
            mastered_at=None,
            mastery_source=None,
            relearned=False,
            advanced=False,
        )

    # 0–4 档
    if not new_day:
        # 当天非首次：不推进、不重排
        return ReviewOutcome(
            step=step,
            status=status,
            due_at=due_at_for(today, interval_days(step)),
            interval_days=interval_days(step),
            repetitions_delta=1,
            correct_delta=1,
            lapse_delta=0,
            consecutive_correct=consecutive_correct + 1,
            last_advanced_on=last_advanced_on,
            mastered_at=mastered_at,
            mastery_source=mastery_source,
            relearned=False,
            advanced=False,
        )

    # 当天首次答对：推进一档
    new_step = min(step + 1, MASTERED_STEP)
    new_cc = consecutive_correct + 1

    # familiar 门槛：第 4 档且连续答对 >= 2
    if new_step >= FAMILIAR_STEP and new_cc >= FAMILIAR_MIN_CONSECUTIVE:
        new_status = MasteryStatus.FAMILIAR
    elif status is MasteryStatus.NEW:
        new_status = MasteryStatus.LEARNING
    else:
        new_status = status

    return ReviewOutcome(
        step=new_step,
        status=new_status,
        due_at=due_at_for(today, interval_days(new_step)),
        interval_days=interval_days(new_step),
        repetitions_delta=1,
        correct_delta=1,
        lapse_delta=0,
        consecutive_correct=new_cc,
        last_advanced_on=today,
        mastered_at=mastered_at,
        mastery_source=mastery_source,
        relearned=False,
        advanced=True,
    )


def _as_utc(dt: datetime) -> datetime:
    """把 naive datetime（SQLite 存储为 UTC）或 aware datetime 统一为 UTC。"""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def due_before_tomorrow(due_at: datetime, *, today: str) -> bool:
    """是否已到期复习：due_at 早于明天 00:00（上海时间）。"""
    year, month, day = (int(part) for part in today.split("-"))
    tomorrow_local = datetime(year, month, day, 0, 0, 0, tzinfo=TIMEZONE) + timedelta(days=1)
    tomorrow_utc = tomorrow_local.astimezone(UTC)
    return _as_utc(due_at) < tomorrow_utc


def local_day_of(dt: datetime) -> str:
    """任意 UTC 时刻对应的当地日期字符串。"""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt.astimezone(TIMEZONE).date().isoformat()
