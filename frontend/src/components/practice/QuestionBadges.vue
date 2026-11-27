<script setup lang="ts">
import { computed } from 'vue'

import type { QuestionDifficulty, QuestionSourceType } from '@/types/practice'

/**
 * 题目徽标组：考试类型、来源、年份、主题、难度、字数。
 *
 * 来源徽标是这一阶段最需要「看清楚」的信息，所以真题、原创模拟题、教材练习
 * 用三种不同颜色，而不是统一一个灰标签；年份只在真题上出现，
 * 避免模拟题被误读成有年份的真题。
 */
const props = withDefaults(
  defineProps<{
    examTypeLabel: string
    sourceType: QuestionSourceType
    sourceTypeLabel: string
    examYear: number | null
    examSession: string | null
    topicLabel: string
    difficulty: QuestionDifficulty
    difficultyLabel: string
    charCount: number
    compact?: boolean
  }>(),
  { compact: false },
)

const sourceClass = computed(() => {
  const map: Record<QuestionSourceType, string> = {
    past_exam: 'bg-warning-soft text-warning',
    mock: 'bg-primary-light text-primary',
    textbook_exercise: 'bg-info-soft text-info',
  }
  return map[props.sourceType]
})

const examClass = computed(() =>
  props.examTypeLabel === '六级'
    ? 'bg-brand-200 text-brand-800'
    : 'bg-brand-100 text-brand-700',
)

const difficultyClass = computed(() => {
  const map: Record<QuestionDifficulty, string> = {
    cet4_basic: 'bg-success-soft text-success',
    cet4_advanced: 'bg-info-soft text-info',
    cet6_advanced: 'bg-warning-soft text-warning',
  }
  return map[props.difficulty]
})

/** 真题才显示年份与批次；没有就不占位，避免出现「2026 年」这类假信息 */
const yearLabel = computed(() =>
  props.sourceType === 'past_exam' && props.examYear ? (props.examSession ?? `${props.examYear}年`) : '',
)
</script>

<template>
  <div
    class="flex flex-wrap items-center gap-1.5"
    :class="compact ? 'text-[11px]' : 'text-caption'"
  >
    <span class="rounded-pill px-2 py-0.5 font-medium" :class="examClass">
      {{ examTypeLabel }}
    </span>
    <span class="rounded-pill px-2 py-0.5 font-medium" :class="sourceClass">
      {{ sourceTypeLabel }}
    </span>
    <span
      v-if="yearLabel"
      class="rounded-pill bg-warning-soft px-2 py-0.5 font-medium text-warning"
    >
      {{ yearLabel }}
    </span>
    <span class="rounded-pill bg-brand-50 px-2 py-0.5 text-body">
      {{ topicLabel }}
    </span>
    <span class="rounded-pill px-2 py-0.5 font-medium" :class="difficultyClass">
      {{ difficultyLabel }}
    </span>
    <span class="rounded-pill bg-brand-50 px-2 py-0.5 text-muted">
      {{ charCount }} 字
    </span>
  </div>
</template>
