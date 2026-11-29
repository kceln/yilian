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
from app.models.study import MasteryStatus, Rating, StudySessionKind
from app.models.vocabulary import (
    ContentReviewStatus,
    PartOfSpeech,
    PhraseType,
    VocabularyDifficulty,
    VocabularyItemType,
    VocabularySourceKind,
    VocabularyTopic,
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


# ============================================================
# 词汇库
# ============================================================

VOCABULARY_TOPIC_LABELS: dict[VocabularyTopic, str] = {
    VocabularyTopic.TRADITIONAL_CULTURE: "中国传统文化",
    VocabularyTopic.TRADITIONAL_FESTIVALS: "传统节日",
    VocabularyTopic.FOOD_CULTURE: "饮食文化",
    VocabularyTopic.ARCHITECTURE: "建筑文化",
    VocabularyTopic.HISTORY: "历史与文化遗产",
    VocabularyTopic.EDUCATION: "教育",
    VocabularyTopic.SCIENCE_TECHNOLOGY: "科技",
    VocabularyTopic.ECONOMY: "经济",
    VocabularyTopic.ECOLOGY_ENVIRONMENT: "生态环境",
    VocabularyTopic.SOCIAL_LIFE: "社会生活",
}

VOCABULARY_TOPIC_ORDER: list[VocabularyTopic] = list(VOCABULARY_TOPIC_LABELS)

# 词性（含空值，用于「全部」占位；空不参与枚举）
PART_OF_SPEECH_LABELS: dict[PartOfSpeech, str] = {
    PartOfSpeech.NOUN: "名词",
    PartOfSpeech.VERB: "动词",
    PartOfSpeech.ADJECTIVE: "形容词",
    PartOfSpeech.ADVERB: "副词",
    PartOfSpeech.PREPOSITION: "介词",
    PartOfSpeech.CONJUNCTION: "连词",
    PartOfSpeech.PRONOUN: "代词",
    PartOfSpeech.NUMERAL: "数词",
    PartOfSpeech.ARTICLE: "冠词",
    PartOfSpeech.INTERJECTION: "感叹词",
    PartOfSpeech.AUXILIARY: "助动词",
}
PART_OF_SPEECH_ORDER: list[PartOfSpeech] = list(PART_OF_SPEECH_LABELS)

PHRASE_TYPE_LABELS: dict[PhraseType, str] = {
    PhraseType.VERB_PHRASE: "动词词组",
    PhraseType.NOUN_PHRASE: "名词词组",
    PhraseType.PREP_PHRASE: "介词词组",
    PhraseType.ADJ_PHRASE: "形容词词组",
    PhraseType.ADV_PHRASE: "副词词组",
    PhraseType.FIXED_EXPRESSION: "固定搭配",
}
PHRASE_TYPE_ORDER: list[PhraseType] = list(PHRASE_TYPE_LABELS)

VOCABULARY_DIFFICULTY_LABELS: dict[VocabularyDifficulty, str] = {
    VocabularyDifficulty.BASIC: "基础",
    VocabularyDifficulty.INTERMEDIATE: "进阶",
    VocabularyDifficulty.ADVANCED: "高级",
}
VOCABULARY_DIFFICULTY_ORDER: list[VocabularyDifficulty] = list(VOCABULARY_DIFFICULTY_LABELS)

VOCABULARY_ITEM_TYPE_LABELS: dict[VocabularyItemType, str] = {
    VocabularyItemType.WORD: "单词",
    VocabularyItemType.PHRASE: "词组",
}

VOCABULARY_SOURCE_KIND_LABELS: dict[VocabularySourceKind, str] = {
    VocabularySourceKind.ORIGINAL: "平台原创",
    VocabularySourceKind.TEXTBOOK: "教材",
    VocabularySourceKind.EXAM_MATERIAL: "真题材料",
    VocabularySourceKind.OTHER_MATERIAL: "其他材料",
}
VOCABULARY_SOURCE_KIND_ORDER: list[VocabularySourceKind] = list(VOCABULARY_SOURCE_KIND_LABELS)

CONTENT_REVIEW_STATUS_LABELS: dict[ContentReviewStatus, str] = {
    ContentReviewStatus.DRAFT: "草稿",
    ContentReviewStatus.PENDING: "待审核",
    ContentReviewStatus.APPROVED: "已审核",
    ContentReviewStatus.REJECTED: "未通过",
}

MASTERY_STATUS_LABELS: dict[MasteryStatus, str] = {
    MasteryStatus.NEW: "未学习",
    MasteryStatus.LEARNING: "学习中",
    MasteryStatus.UNFAMILIAR: "不熟悉",
    MasteryStatus.FAMILIAR: "基本掌握",
    MasteryStatus.MASTERED: "已掌握",
}

RATING_LABELS: dict[Rating, str] = {
    Rating.FORGOT: "不认识",
    Rating.FUZZY: "模糊",
    Rating.KNOWN: "认识",
}

STUDY_SESSION_KIND_LABELS: dict[StudySessionKind, str] = {
    StudySessionKind.RECITE: "单词背诵",
    StudySessionKind.DRILL: "专项练习",
    StudySessionKind.REVIEW: "复习",
}
