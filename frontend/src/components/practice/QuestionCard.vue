<script setup lang="ts">
import { computed } from 'vue'
import { ArrowRight, EditPen } from '@element-plus/icons-vue'

import QuestionBadges from './QuestionBadges.vue'
import type { QuestionListItem } from '@/types/practice'

const props = withDefaults(
  defineProps<{
    question: QuestionListItem
    /**
     * 详情页前缀。私人材料与公开题库是两条独立的路由，
     * 复用同一个卡片组件时必须显式区分，否则私人题点了会跳进公开详情页、
     * 然后被 404 挡住——看起来像「点了没反应」。
     */
    basePath?: string
  }>(),
  { basePath: '/practice/questions' },
)

const detailLink = computed(() => `${props.basePath}/${props.question.slug}`)
</script>

<template>
  <RouterLink
    :to="detailLink"
    class="group flex h-full flex-col rounded-card border border-line bg-surface p-5 no-underline shadow-card transition-all duration-200 hover:-translate-y-0.5 hover:border-line-strong hover:shadow-card-hover focus-visible:ring-2 focus-visible:ring-primary/40 focus-visible:outline-none"
  >
    <h3
      class="m-0 text-h3 font-semibold text-title transition-colors group-hover:text-primary"
    >
      {{ question.title }}
    </h3>

    <div class="mt-2.5">
      <QuestionBadges
        :exam-type-label="question.exam_type_label"
        :source-type="question.source_type"
        :source-type-label="question.source_type_label"
        :exam-year="question.exam_year"
        :exam-session="question.exam_session"
        :topic-label="question.topic_label"
        :difficulty="question.difficulty"
        :difficulty-label="question.difficulty_label"
        :char-count="question.char_count"
        compact
      />
    </div>

    <p class="mt-3 mb-0 line-clamp-3 text-[13px] leading-relaxed text-body">
      {{ question.chinese_preview }}
    </p>

    <div class="mt-auto flex items-center justify-between border-t border-line pt-3">
      <span class="inline-flex items-center gap-1 text-caption text-muted">
        <el-icon :size="13"><EditPen /></el-icon>
        整段翻译练习
      </span>
      <span class="inline-flex items-center gap-1 text-caption font-medium text-primary">
        开始练习
        <el-icon
          :size="14"
          class="transition-transform duration-200 group-hover:translate-x-0.5"
        >
          <ArrowRight />
        </el-icon>
      </span>
    </div>
  </RouterLink>
</template>
