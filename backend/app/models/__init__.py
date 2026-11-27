"""ORM 模型统一入口。

Alembic 的 env.py 只 import 这个包，因此**新增模型必须在这里导出**，
否则 autogenerate 发现不了对应的表。
"""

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
from app.models.base import TimestampMixin
from app.models.practice import (
    AttemptStatus,
    AuthorizationStatus,
    ExamType,
    GradingStatus,
    QuestionDifficulty,
    QuestionSourceType,
    QuestionTopic,
    TranslationAttempt,
    TranslationGrading,
    TranslationQuestion,
    VerificationStatus,
)

__all__ = [
    "AnnotationType",
    "Article",
    "ArticleAnnotation",
    "ArticleCategory",
    "ArticleLevel",
    "ArticleSentence",
    "ArticleStatus",
    "AttemptStatus",
    "AuthorizationStatus",
    "ContentSourceType",
    "ExamType",
    "GradingStatus",
    "QuestionDifficulty",
    "QuestionSourceType",
    "QuestionTopic",
    "TimestampMixin",
    "TranslationAttempt",
    "TranslationGrading",
    "TranslationQuestion",
    "VerificationStatus",
]
