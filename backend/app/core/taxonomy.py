"""内容分类字典：枚举代码 → 中文展示名。

中文展示名只在后端维护一份，接口直接返回 label 字段，
前端不再重复维护一份映射，避免两边命名漂移。
"""

from app.models.article import (
    AnnotationType,
    ArticleCategory,
    ArticleLevel,
    ContentSourceType,
)
from app.models.practice import (
    AttemptStatus,
    AuthorizationStatus,
    ExamType,
    QuestionDifficulty,
    QuestionSourceType,
    QuestionTopic,
    VerificationStatus,
)

CATEGORY_LABELS: dict[ArticleCategory, str] = {
    ArticleCategory.TRADITIONAL_CULTURE: "中国传统文化",
    ArticleCategory.CHINESE_HISTORY: "中国历史",
    ArticleCategory.SOCIAL_DEVELOPMENT: "社会发展",
    ArticleCategory.TECHNOLOGY_INNOVATION: "科技创新",
    ArticleCategory.EDUCATION_CULTURE: "教育与文化",
    ArticleCategory.ECOLOGY_ENVIRONMENT: "生态与环境",
}

LEVEL_LABELS: dict[ArticleLevel, str] = {
    ArticleLevel.CET4_BASIC: "四级基础",
    ArticleLevel.CET4_ADVANCED: "四级进阶",
    ArticleLevel.CET6_ADVANCED: "六级进阶",
}

SOURCE_TYPE_LABELS: dict[ContentSourceType, str] = {
    ContentSourceType.ORIGINAL: "平台原创练习素材",
    ContentSourceType.PAST_EXAM: "历年真题",
    ContentSourceType.TEXTBOOK: "教材配套素材",
}

ANNOTATION_TYPE_LABELS: dict[AnnotationType, str] = {
    AnnotationType.VOCABULARY: "重点词汇",
    AnnotationType.PHRASE: "重点短语",
    AnnotationType.SENTENCE_PATTERN: "重点句型",
}

# 分类 / 难度的展示顺序（前端筛选栏按此顺序渲染）
CATEGORY_ORDER: list[ArticleCategory] = list(CATEGORY_LABELS)
LEVEL_ORDER: list[ArticleLevel] = list(LEVEL_LABELS)


# ============================================================
# 题库与练习
# ============================================================

EXAM_TYPE_LABELS: dict[ExamType, str] = {
    ExamType.CET4: "四级",
    ExamType.CET6: "六级",
}

QUESTION_SOURCE_LABELS: dict[QuestionSourceType, str] = {
    QuestionSourceType.PAST_EXAM: "历年真题",
    QuestionSourceType.MOCK: "平台原创模拟题",
    QuestionSourceType.TEXTBOOK_EXERCISE: "教材配套练习",
}

TOPIC_LABELS: dict[QuestionTopic, str] = {
    QuestionTopic.PHILOSOPHY_RELIGION: "哲学与宗教",
    QuestionTopic.LITERATURE: "文学",
    QuestionTopic.ART: "艺术",
    QuestionTopic.EDUCATION: "教育",
    QuestionTopic.SCIENCE_TECHNOLOGY: "科技",
    QuestionTopic.SPORTS: "体育",
    QuestionTopic.TRADITIONAL_FESTIVALS: "传统节日",
    QuestionTopic.FOOD_CULTURE: "饮食文化",
    QuestionTopic.CLOTHING: "服饰",
    QuestionTopic.ARCHITECTURE: "建筑",
    QuestionTopic.TOURISM_CITIES: "旅游城市",
    QuestionTopic.WORLD_HERITAGE: "世界遗产",
    QuestionTopic.ECONOMY_SOCIETY: "经济与社会",
}

QUESTION_DIFFICULTY_LABELS: dict[QuestionDifficulty, str] = {
    QuestionDifficulty.CET4_BASIC: "四级基础",
    QuestionDifficulty.CET4_ADVANCED: "四级进阶",
    QuestionDifficulty.CET6_ADVANCED: "六级进阶",
}

VERIFICATION_LABELS: dict[VerificationStatus, str] = {
    VerificationStatus.PENDING: "待核验",
    VerificationStatus.VERIFIED: "已核验",
    VerificationStatus.REJECTED: "未通过",
}

AUTHORIZATION_LABELS: dict[AuthorizationStatus, str] = {
    AuthorizationStatus.PENDING: "待确认",
    AuthorizationStatus.AUTHORIZED: "已授权",
    AuthorizationStatus.UNAUTHORIZED: "未授权",
    AuthorizationStatus.INTERNAL_ONLY: "仅内部使用",
}

ATTEMPT_STATUS_LABELS: dict[AttemptStatus, str] = {
    AttemptStatus.DRAFT: "草稿",
    AttemptStatus.SUBMITTED: "已提交",
}

EXAM_TYPE_ORDER: list[ExamType] = list(EXAM_TYPE_LABELS)
QUESTION_SOURCE_ORDER: list[QuestionSourceType] = list(QUESTION_SOURCE_LABELS)
TOPIC_ORDER: list[QuestionTopic] = list(TOPIC_LABELS)
DIFFICULTY_ORDER: list[QuestionDifficulty] = list(QUESTION_DIFFICULTY_LABELS)
