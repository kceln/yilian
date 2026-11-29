"""综合学习报告数据结构（第十七阶段）。"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class TopicStats(BaseModel):
    """单个主题的学习情况。"""

    topic: str
    label: str
    total: int = 0
    learned: int = 0
    mastered: int = 0
    familiar: int = 0
    review_due: int = 0
    weak: int = 0
    is_weak_topic: bool = False


class TrendPoint(BaseModel):
    """每日学习量趋势点（分模块）。"""

    date: str
    recite: int = 0
    drill: int = 0
    sentence: int = 0
    practice: int = 0


class MasteryTrendPoint(BaseModel):
    """词汇掌握数量变化点。"""

    date: str
    mastered: int = 0


class WrongItem(BaseModel):
    """近期错误较多的词。"""

    item_id: int
    display_text: str
    wrong_times: int = 0


class StaleItem(BaseModel):
    """长期未复习的词。"""

    item_id: int
    display_text: str
    status: str
    days_since: int = 0


class TodayTask(BaseModel):
    """今日建议任务。"""

    kind: str
    title: str
    count: int = 0
    route: str
    description: str = ""


class GoalProgress(BaseModel):
    """今日目标完成对照。"""

    new_words_done: int = 0
    review_done: int = 0
    drill_done: int = 0
    sentence_done: int = 0
    practice_done: int = 0


class ReportCounts(BaseModel):
    """报告核心计数（区分各模块口径）。"""

    # 词汇掌握（累计，基于复习算法状态行）
    learned_words: int = 0
    mastered_words: int = 0
    familiar_words: int = 0
    learning_words: int = 0
    unfamiliar_words: int = 0
    review_due: int = 0
    wrong_words: int = 0
    # 模块量（范围内）
    new_words_range: int = 0
    recite_range: int = 0
    drill_range: int = 0
    sentence_range: int = 0
    practice_range: int = 0
    # 模块累计
    drill_answers_total: int = 0
    drill_correct_total: int = 0
    drill_accuracy: int | None = None
    sentence_total: int = 0
    practice_total: int = 0
    completed_sessions: int = 0


class ReportOut(BaseModel):
    """综合学习报告。"""

    range: str
    today: str
    timezone: str
    has_duration_data: bool = False
    daily_duration_minutes: int | None = None
    counts: ReportCounts
    topics: list[TopicStats] = Field(default_factory=list)
    weak_topics: list[TopicStats] = Field(default_factory=list)
    recent_wrong_items: list[WrongItem] = Field(default_factory=list)
    stale_items: list[StaleItem] = Field(default_factory=list)
    daily_trend: list[TrendPoint] = Field(default_factory=list)
    mastery_trend: list[MasteryTrendPoint] = Field(default_factory=list)
    tasks: list[TodayTask] = Field(default_factory=list)
    goals: dict = Field(default_factory=dict)
    goal_progress: GoalProgress = Field(default_factory=GoalProgress)


class StudyGoalIn(BaseModel):
    """更新学习目标（0 = 未设置该目标）。"""

    daily_new_words: int | None = Field(default=None, ge=0, le=500)
    daily_review_words: int | None = Field(default=None, ge=0, le=1000)
    daily_drill_questions: int | None = Field(default=None, ge=0, le=500)
    daily_sentences: int | None = Field(default=None, ge=0, le=500)


class StudyGoalOut(BaseModel):
    """学习目标。"""

    daily_new_words: int = 0
    daily_review_words: int = 0
    daily_drill_questions: int = 0
    daily_sentences: int = 0
