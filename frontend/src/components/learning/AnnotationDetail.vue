<script setup lang="ts">
import { computed } from 'vue'

import type { AnnotationType, ArticleAnnotation } from '@/types/article'

const props = defineProps<{ annotation: ArticleAnnotation }>()

/** 三种标注类型的标识色，与正文下划线样式保持一致 */
const badgeClass = computed(() => {
  const map: Record<AnnotationType, string> = {
    vocabulary: 'bg-success-soft text-success',
    phrase: 'bg-brand-100 text-brand-700',
    sentence_pattern: 'bg-info-soft text-info',
  }
  return map[props.annotation.annotation_type]
})
</script>

<template>
  <div class="w-full">
    <!-- 类型 + 词性 -->
    <div class="flex flex-wrap items-center gap-2">
      <span
        class="rounded-pill px-2 py-0.5 text-[11px] font-medium"
        :class="badgeClass"
      >
        {{ annotation.annotation_type_label }}
      </span>
      <span v-if="annotation.part_of_speech" class="text-caption text-muted">
        {{ annotation.part_of_speech }}
      </span>
    </div>

    <!-- 重点内容：中英对照 -->
    <p class="mt-2 mb-0 text-h3 font-semibold text-primary">
      {{ annotation.english_text }}
    </p>
    <p class="mt-0.5 mb-0 text-body text-title">
      {{ annotation.chinese_text }}
    </p>

    <!-- 释义 -->
    <div class="mt-2.5 rounded-control bg-brand-50 px-3 py-2">
      <p class="m-0 text-[11px] font-medium tracking-wide text-muted">释义</p>
      <p class="mt-0.5 mb-0 text-body text-title">{{ annotation.meaning }}</p>
    </div>

    <!-- 用法 / 翻译技巧 -->
    <div v-if="annotation.explanation" class="mt-2.5">
      <p class="m-0 text-[11px] font-medium tracking-wide text-muted">
        用法说明与翻译技巧
      </p>
      <p class="mt-0.5 mb-0 text-body leading-relaxed text-body">
        {{ annotation.explanation }}
      </p>
    </div>

    <!-- 例句 -->
    <div v-if="annotation.example_en" class="mt-2.5 border-t border-line pt-2.5">
      <p class="m-0 text-[11px] font-medium tracking-wide text-muted">例句</p>
      <p class="mt-0.5 mb-0 text-body leading-relaxed text-body">
        {{ annotation.example_en }}
      </p>
      <p v-if="annotation.example_zh" class="mt-0.5 mb-0 text-caption text-muted">
        {{ annotation.example_zh }}
      </p>
    </div>
  </div>
</template>
