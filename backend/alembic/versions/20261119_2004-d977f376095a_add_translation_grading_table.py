"""add translation grading table

第六阶段：AI 批改记录表。

- translation_gradings：一次批改一行，只追加不覆盖，同一份答案可反复批改
- 记录 model_provider / model_name / prompt_version / is_mock，保证可追溯
- grading_status=successed 时才允许有 total_score；失败必须留 error_message

本次迁移只做 CREATE，不改动已有表；downgrade 只删本表。
外键指向 translation_attempts，级联删除：删练习记录时其批改记录一并清理。

Revision ID: d977f376095a
Revises: dc957e9f0eb7
Create Date: 2026-11-19 20:04:57.269425+08:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd977f376095a'
down_revision: Union[str, None] = 'dc957e9f0eb7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('translation_gradings',
    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
    sa.Column('attempt_id', sa.Integer(), nullable=False, comment='所属练习记录'),
    sa.Column('model_provider', sa.String(length=32), nullable=False, comment='模型供应商，如 deepseek / mock'),
    sa.Column('model_name', sa.String(length=64), nullable=False, comment='模型名称，如 deepseek-chat'),
    sa.Column('prompt_version', sa.String(length=32), nullable=False, comment='提示词版本号，改提示词必须同步升版本'),
    sa.Column('is_mock', sa.Boolean(), server_default='0', nullable=False, comment='true 表示结果来自 mock provider，只能用于测试，不得当作真实批改'),
    sa.Column('total_score', sa.Integer(), nullable=True, comment='总分，15 分制；批改失败时为空'),
    sa.Column('max_score', sa.Integer(), server_default='15', nullable=False, comment='满分，固定 15'),
    sa.Column('score_band', sa.String(length=32), nullable=True, comment='评分档次，由后端按总分推导，不取模型自报'),
    sa.Column('overall_comment', sa.Text(), nullable=True, comment='整体评价'),
    sa.Column('strengths', sa.JSON(), nullable=True, comment='本次做得好的地方'),
    sa.Column('major_issues', sa.JSON(), nullable=True, comment='主要问题列表'),
    sa.Column('sentence_feedback', sa.JSON(), nullable=True, comment='逐句诊断：原文 / 用户译文 / 问题类型 / 原因 / 建议'),
    sa.Column('corrected_translation', sa.Text(), nullable=True, comment='AI 建议译文；不是官方答案，前端必须标注'),
    sa.Column('alternative_expressions', sa.JSON(), nullable=True, comment='可替换的表达方式'),
    sa.Column('vocabulary_feedback', sa.JSON(), nullable=True, comment='词汇与搭配诊断（辅助诊断，非官方分项）'),
    sa.Column('grammar_feedback', sa.JSON(), nullable=True, comment='语法诊断（辅助诊断，非官方分项）'),
    sa.Column('coherence_feedback', sa.JSON(), nullable=True, comment='连贯性诊断（辅助诊断，非官方分项）'),
    sa.Column('improvement_suggestions', sa.JSON(), nullable=True, comment='提分建议：top_issues / vocabulary / sentence_patterns / recurring_mistakes / next_time_tips'),
    sa.Column('grading_status', sa.Enum('running', 'succeeded', 'failed', name='translation_grading_status', native_enum=False, length=32), nullable=False),
    sa.Column('error_message', sa.Text(), nullable=True, comment='失败原因；成功时为空'),
    sa.Column('answer_snapshot', sa.Text(), server_default='', nullable=False, comment='批改时看到的译文副本'),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False, comment='创建时间'),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False, comment='更新时间'),
    sa.ForeignKeyConstraint(['attempt_id'], ['translation_attempts.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('translation_gradings', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_translation_gradings_attempt_id'), ['attempt_id'], unique=False)
        batch_op.create_index('ix_translation_gradings_attempt', ['attempt_id', 'created_at'], unique=False)
        batch_op.create_index('ix_translation_gradings_status', ['grading_status'], unique=False)


def downgrade() -> None:
    with op.batch_alter_table('translation_gradings', schema=None) as batch_op:
        batch_op.drop_index('ix_translation_gradings_status')
        batch_op.drop_index('ix_translation_gradings_attempt')
        batch_op.drop_index(batch_op.f('ix_translation_gradings_attempt_id'))

    op.drop_table('translation_gradings')
