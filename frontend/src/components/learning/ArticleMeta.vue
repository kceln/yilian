<script setup lang="ts">
import { Clock } from '@element-plus/icons-vue'
import { computed } from 'vue'

import type { ArticleLevel, ContentSourceType } from '@/types/article'

const props = defineProps<{
  categoryLabel: string
  levelLabel: string
  level: ArticleLevel
  estimatedMinutes: number
  sourceType: ContentSourceType
  sourceLabel: string
  /** 换行更紧凑的尺寸，用于列表卡片 */
  compact?: boolean
}>()

/** 难度用不同但协调的浅色标识，避免全部同色导致层级不可辨 */
const levelClass = computed(() => {
  const map: Record<ArticleLevel, string> = {
    cet4_basic: 'bg-success-soft text-success',
    cet4_advanced: 'bg-info-soft text-info',
    cet6_advanced: 'bg-warning-soft text-warning',
  }
  return map[props.level]
})

const sourceClass = computed(() => {
  const map: Record<ContentSourceType, string> = {
    past_exam: 'bg-warning-soft text-warning',
    textbook: 'bg-info-soft text-info',
    original: 'bg-brand-100 text-brand-700',
  }
  return map[props.sourceType]
})

/** 徽标短文案：详情页的完整来源说明另见 sourceLabel */
const sourceBadge = computed(() => {
  const map: Record<ContentSourceType, string> = {
    past_exam: '历年真题',
    textbook: '教材素材',
    original: '原创练习素材',
  }
  return map[props.sourceType]
})
</script>

<template>
  <div
    class="flex flex-wrap items-center gap-1.5"
    :class="compact ? 'text-[11px]' : 'text-caption'"
  >
    <span class="rounded-pill bg-primary-light px-2 py-0.5 font-medium text-primary">
      {{ categoryLabel }}
    </span>
    <span class="rounded-pill px-2 py-0.5 font-medium" :class="levelClass">
      {{ levelLabel }}
    </span>
    <span class="inline-flex items-center gap-1 rounded-pill bg-brand-50 px-2 py-0.5 text-muted">
      <el-icon :size="12"><Clock /></el-icon>
      {{ estimatedMinutes }} 分钟
    </span>
    <span
      class="rounded-pill px-2 py-0.5"
      :class="sourceClass"
      :title="sourceLabel"
    >
      {{ sourceBadge }}
    </span>
  </div>
</template>
