/** 管理后台专用展示映射（后端 taxonomy 未覆盖的枚举，前端集中维护一份） */

export const REVIEW_STATUS_LABELS: Record<string, string> = {
  draft: '草稿',
  pending: '待审核',
  approved: '已审核',
  rejected: '未通过',
}

export const REVIEW_STATUS_TAG: Record<string, string> = {
  draft: 'info',
  pending: 'warning',
  approved: 'success',
  rejected: 'danger',
} as const

export const ITEM_TYPE_LABELS: Record<string, string> = {
  word: '单词',
  phrase: '词组',
}

export const DIFFICULTY_LABELS: Record<string, string> = {
  basic: '基础',
  intermediate: '进阶',
  advanced: '高级',
}

export const TOPIC_LABELS: Record<string, string> = {
  traditional_culture: '中国传统文化',
  traditional_festivals: '传统节日',
  food_culture: '饮食文化',
  architecture: '建筑文化',
  history: '历史与文化遗产',
  education: '教育',
  science_technology: '科技',
  economy: '经济',
  ecology_environment: '生态环境',
  social_life: '社会生活',
}

export const PART_OF_SPEECH_LABELS: Record<string, string> = {
  n: '名词',
  v: '动词',
  adj: '形容词',
  adv: '副词',
  prep: '介词',
  conj: '连词',
  pron: '代词',
  num: '数词',
  art: '冠词',
  interj: '感叹词',
  aux: '助动词',
}

export const EXAM_TYPE_LABELS: Record<string, string> = {
  cet4: '四级',
  cet6: '六级',
}

export const SOURCE_KIND_LABELS: Record<string, string> = {
  original: '平台原创',
  textbook: '教材',
  exam_material: '真题材料',
  other_material: '其他材料',
}

export const AUDIT_ACTION_LABELS: Record<string, string> = {
  approve: '通过审核',
  publish: '通过并发布',
  reject: '退回修改',
  unpublish: '下架',
  batch_publish: '批量发布',
  edit: '修改词条',
  mark_review: '标记待复核',
}

export const CREATED_VIA_LABELS: Record<string, string> = {
  manual: '人工录入',
  ai_assisted: 'AI 辅助',
  imported: '批量导入',
}
