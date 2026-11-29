"""词汇专项练习接口的数据结构（第十三阶段，需要 X-Client-Id）。

与「单词背诵」（schemas/study.py）的区别：背诵是自评（rating），专项练习是
自动判分（选择正确选项）。这里只定义专项练习特有的入参 / 返回结构，底层复用
`VocabularyStudySession` / `VocabularyStudySessionItem` / `VocabularyReviewLog`。
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class DrillOption(BaseModel):
    """一个选项。"""

    text: str
    correct: bool = False


class DrillQuestion(BaseModel):
    """一道题（不含正确答案，作答后由服务端判定）。"""

    session_item_id: int
    position: int
    item_id: int
    type: str
    prompt: str
    prompt_phonetic: str | None = None
    prompt_hint: str = ""
    options: list[DrillOption] = Field(default_factory=list)
    status: str = "pending"


class DrillStartIn(BaseModel):
    """开始一次专项练习。"""

    mode: str = Field(
        default="mixed",
        description="练习模式：en_to_zh / zh_to_en / meaning_choice / collocation / mixed",
    )
    scope: dict | None = Field(
        default=None,
        description="练习范围：exam_type(cet4/cet6) / topic / item_type(word/phrase)",
    )
    special: str | None = Field(
        default=None, description="专项：wrong=错词 / due=到期复习，为空则普通练习"
    )
    only_type: str | None = Field(
        default=None, description="只练单词(word)或只练词组(phrase)，与 scope.item_type 等价"
    )
    count: int = Field(default=20, ge=5, le=50, description="题量")
    seed: int | None = Field(default=None, description="可选的随机种子，用于可复现测试")
    item_ids: list[int] | None = Field(
        default=None,
        description="本次错题精确重练：只对这些词条出题（需已发布），不混入其它词汇",
    )


class DrillStartOut(BaseModel):
    """开始练习的返回：会话 id + 全部题目 + 被跳过的词条。"""

    session_id: int
    total: int
    questions: list[DrillQuestion] = Field(default_factory=list)
    skipped: list[int] = Field(default_factory=list)


class DrillSessionOut(BaseModel):
    """读取练习会话（含已答状态）。"""

    session_id: int
    status: str
    total: int
    questions: list[DrillQuestion] = Field(default_factory=list)


class DrillAnswerIn(BaseModel):
    """提交一题答案。"""

    session_item_id: int
    client_event_id: str = Field(min_length=8, max_length=64)
    chosen: str = Field(description="所选选项文本")
    response_ms: int | None = Field(default=None, ge=0)


class DrillProgress(BaseModel):
    """作答进度。"""

    answered: int
    total: int
    correct: int


class DrillWrongItem(BaseModel):
    """错题条目。"""

    item_id: int
    text: str
    user_answer: str | None = None
    correct_answer: str | None = None


class DrillRecommendItem(BaseModel):
    """建议复习的词汇。"""

    item_id: int
    text: str


class DrillResult(BaseModel):
    """练习结果。"""

    total: int
    correct: int
    wrong: int
    accuracy: int
    topics: list[str] = Field(default_factory=list)
    wrong_items: list[DrillWrongItem] = Field(default_factory=list)
    recommend_review: list[DrillRecommendItem] = Field(default_factory=list)
    study_date: str


class DrillAnswerOut(BaseModel):
    """提交一题后的返回。"""

    is_correct: bool
    correct_answer: str
    explanation: str | None = None
    progress: DrillProgress
    finished: bool
    result: DrillResult | None = None


class DrillHistoryItem(BaseModel):
    """历史练习记录条目。"""

    id: int
    status: str
    study_date: str
    mode: str
    total: int
    answered: int
    correct: int
    finished_at: datetime | None = None
    created_at: datetime
