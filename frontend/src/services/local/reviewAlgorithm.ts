/**
 * 间隔复习算法（纯前端版，与后端 app/core/review.py 严格对齐）。
 *
 * 这是「口径一致」的硬约束：间隔档位、状态转换、同日推进限制，
 * 必须与后端 apply_rating 完全一致。改动后端算法时必须同步此文件。
 *
 * 间隔档位（天）：0 / 1 / 3 / 7 / 15 / 30
 * - 熟悉（known）：跨日首次答对推进一档；第 4 档且连续答对 >= 2 进入基本掌握
 * - 不认识（forgot）：降档；mastered 降回 learning 回到 1 档
 * - 模糊（fuzzy）：不降档、不推进，清零连续答对
 * - 同一天重复反馈不能重复推进档位（last_advanced_on 记录当地日期）
 * - 第 5 档（30 天）不同日期再答对 → 已掌握
 */

export type Rating = 'forgot' | 'fuzzy' | 'known'
export type MasteryStatus = 'new' | 'learning' | 'unfamiliar' | 'familiar' | 'mastered'

export const INTERVALS: readonly number[] = [0, 1, 3, 7, 15, 30]
export const ALGORITHM_VERSION = 'ladder-1'

const FAMILIAR_STEP = 4
const FAMILIAR_MIN_CONSECUTIVE = 2
const MASTERED_STEP = 5

const APP_TIMEZONE = 'Asia/Shanghai'

/** 把任意时刻归一到上海日历日字符串（YYYY-MM-DD）。 */
export function todayStr(now: Date = new Date()): string {
  return formatLocalDate(now)
}

/** 把 Date 转成上海日历日字符串。 */
function formatLocalDate(d: Date): string {
  const parts = new Intl.DateTimeFormat('en-CA', {
    timeZone: APP_TIMEZONE,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  }).format(d)
  return parts // en-CA 输出 YYYY-MM-DD
}

/** 计算上海时区某个本地时刻对应的 UTC 时刻。 */
function zonedDateTimeToUtc(
  year: number,
  month: number,
  day: number,
  hour: number,
  minute: number,
  second: number,
): Date {
  // 用 Intl 反向求：先构造一个「假装是上海时间」的字符串，再用偏移校正
  const offsetMinutes = getTimezoneOffsetMinutes(APP_TIMEZONE, year, month, day)
  const utcMs = Date.UTC(year, month - 1, day, hour - offsetMinutes / 60, minute, second)
  return new Date(utcMs)
}

/** 获取某时区在指定日期的 UTC 偏移（分钟），带 DST 意识。 */
function getTimezoneOffsetMinutes(
  timeZone: string,
  year: number,
  month: number,
  day: number,
): number {
  // 用已知时区偏移探测：构造两个相邻 UTC 时刻，比较它们在目标时区显示的本地时间
  const utcMidnight = Date.UTC(year, month - 1, day, 0, 0, 0)
  const dtf = new Intl.DateTimeFormat('en-US', {
    timeZone,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false,
  })
  const parts = dtf.formatToParts(new Date(utcMidnight))
  const get = (type: string) => Number(parts.find((p) => p.type === type)?.value ?? 0)
  const localHour = parts.find((p) => p.type === 'dayPeriod') ? get('hour') % 12 : get('hour')
  const localMin = get('minute')
  const localSec = get('second')
  // 该 UTC 时刻在目标时区显示为 localHour:localMin:localSec，本地当天零点对应的 UTC = utcMidnight - localOffset
  // 偏移（分钟）= 目标时区本地时间 - UTC 时间
  const localMsOfDay = (localHour * 60 + localMin) * 60 + localSec
  return localMsOfDay / 60
}

function intervalDays(step: number): number {
  const idx = Math.max(0, Math.min(step, INTERVALS.length - 1))
  return INTERVALS[idx]
}

/** 下次复习时间：day + days 天的上海 00:00，转 UTC 后输出 ISO 字符串。 */
export function dueAtFor(day: string, days: number): string {
  const [y, m, d] = day.split('-').map(Number)
  const utc = new Date(
    zonedDateTimeToUtc(y, m, d, 0, 0, 0).getTime() + days * 24 * 60 * 60 * 1000,
  )
  return utc.toISOString()
}

function isNewDay(lastAdvancedOn: string | null, today: string): boolean {
  if (lastAdvancedOn === null) return true
  return lastAdvancedOn < today
}

export interface ReviewOutcome {
  step: number
  status: MasteryStatus
  dueAt: string
  intervalDays: number
  repetitionsDelta: number
  correctDelta: number
  lapseDelta: number
  consecutiveCorrect: number
  lastAdvancedOn: string | null
  masteredAt: string | null
  masterySource: 'algorithm' | null
  advanced: boolean
}

export interface ApplyRatingInput {
  rating: Rating
  step: number
  status: MasteryStatus
  consecutiveCorrect: number
  lastAdvancedOn: string | null
  masteredAt: string | null
  masterySource: 'algorithm' | 'manual' | null
  today: string
  now: Date
}

/** 按一次自评更新学习状态，完整实现后端 design 5.2 的状态转换表。 */
export function applyRating(input: ApplyRatingInput): ReviewOutcome {
  const { rating, step, status, consecutiveCorrect, lastAdvancedOn, masteredAt, masterySource, today, now } = input
  const isMastered = status === 'mastered'

  if (rating === 'forgot') {
    let newStep: number
    let newStatus: MasteryStatus
    if (isMastered) {
      newStep = 1
      newStatus = 'learning'
    } else if (step >= 4) {
      newStep = 2
      newStatus = status
    } else if (step >= 2) {
      newStep = 1
      newStatus = status
    } else {
      newStep = 0
      newStatus = status
    }
    const days = intervalDays(newStep)
    return {
      step: newStep,
      status: newStatus,
      dueAt: dueAtFor(today, days),
      intervalDays: days,
      repetitionsDelta: 1,
      correctDelta: 0,
      lapseDelta: 1,
      consecutiveCorrect: 0,
      lastAdvancedOn,
      masteredAt: isMastered ? null : masteredAt,
      masterySource: isMastered ? null : (masterySource as 'algorithm' | null),
      advanced: false,
    }
  }

  if (rating === 'fuzzy') {
    const days = intervalDays(step)
    return {
      step,
      status,
      dueAt: dueAtFor(today, days),
      intervalDays: days,
      repetitionsDelta: 1,
      correctDelta: 0,
      lapseDelta: 0,
      consecutiveCorrect: 0,
      lastAdvancedOn,
      masteredAt,
      masterySource: masterySource as 'algorithm' | null,
      advanced: false,
    }
  }

  // rating === 'known'
  const newDay = isNewDay(lastAdvancedOn, today)

  if (step >= MASTERED_STEP) {
    if (newDay) {
      return {
        step: MASTERED_STEP,
        status: 'mastered',
        dueAt: dueAtFor(today, intervalDays(MASTERED_STEP)),
        intervalDays: intervalDays(MASTERED_STEP),
        repetitionsDelta: 1,
        correctDelta: 1,
        lapseDelta: 0,
        consecutiveCorrect: consecutiveCorrect + 1,
        lastAdvancedOn: today,
        masteredAt: now.toISOString(),
        masterySource: 'algorithm',
        advanced: false,
      }
    }
    return {
      step: MASTERED_STEP,
      status: 'familiar',
      dueAt: dueAtFor(today, intervalDays(MASTERED_STEP)),
      intervalDays: intervalDays(MASTERED_STEP),
      repetitionsDelta: 1,
      correctDelta: 1,
      lapseDelta: 0,
      consecutiveCorrect: consecutiveCorrect + 1,
      lastAdvancedOn,
      masteredAt: null,
      masterySource: null,
      advanced: false,
    }
  }

  if (!newDay) {
    return {
      step,
      status,
      dueAt: dueAtFor(today, intervalDays(step)),
      intervalDays: intervalDays(step),
      repetitionsDelta: 1,
      correctDelta: 1,
      lapseDelta: 0,
      consecutiveCorrect: consecutiveCorrect + 1,
      lastAdvancedOn,
      masteredAt,
      masterySource: masterySource as 'algorithm' | null,
      advanced: false,
    }
  }

  const newStep = Math.min(step + 1, MASTERED_STEP)
  const newCc = consecutiveCorrect + 1

  let newStatus: MasteryStatus
  if (newStep >= FAMILIAR_STEP && newCc >= FAMILIAR_MIN_CONSECUTIVE) {
    newStatus = 'familiar'
  } else if (status === 'new') {
    newStatus = 'learning'
  } else {
    newStatus = status
  }

  return {
    step: newStep,
    status: newStatus,
    dueAt: dueAtFor(today, intervalDays(newStep)),
    intervalDays: intervalDays(newStep),
    repetitionsDelta: 1,
    correctDelta: 1,
    lapseDelta: 0,
    consecutiveCorrect: newCc,
    lastAdvancedOn: today,
    masteredAt,
    masterySource: masterySource as 'algorithm' | null,
    advanced: true,
  }
}

/** 是否已到期复习：dueAt 早于明天 00:00（上海时间）。 */
export function dueBeforeTomorrow(dueAt: string, today: string): boolean {
  const [y, m, d] = today.split('-').map(Number)
  const tomorrowUtc = zonedDateTimeToUtc(y, m, d, 0, 0, 0).getTime() + 24 * 60 * 60 * 1000
  return new Date(dueAt).getTime() < tomorrowUtc
}
