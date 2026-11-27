<script setup lang="ts">
import { computed } from 'vue'

import AnnotationDetail from './AnnotationDetail.vue'
import type { AnnotationType, ArticleAnnotation, TextLanguage } from '@/types/article'

const props = defineProps<{
  /** 该语言的完整原文 */
  text: string
  /** 句子内的全部标注（本组件按语言自行取对应区间） */
  annotations: ArticleAnnotation[]
  language: TextLanguage
  /** 当前选中的标注 id，用于高亮 */
  activeId: number | null
  /** true：桌面端，标注自带 Popover；false：移动端，交给父级底部抽屉 */
  inlinePopover: boolean
}>()

const emit = defineEmits<{ (e: 'select', annotation: ArticleAnnotation): void }>()

interface Segment {
  key: string
  text: string
  annotation?: ArticleAnnotation
}

/**
 * 按字符区间把原文切成「普通文本 / 标注片段」交替的序列。
 *
 * 必须按数据库保存的偏移切片，不能用字符串替换：
 * 一是替换会让重复词全部被标红，二是标注长度变化后位置会漂移。
 * 后端已保证同句同语言不重叠，这里再做一次防御性跳过，
 * 保证即使出现脏数据也只会少标一处，而不会把整段切乱。
 */
const segments = computed<Segment[]>(() => {
  const spans = props.annotations
    .map((annotation) => ({
      annotation,
      start:
        props.language === 'en' ? annotation.english_start : annotation.chinese_start,
      end: props.language === 'en' ? annotation.english_end : annotation.chinese_end,
    }))
    .filter((span) => span.start >= 0 && span.start < span.end)
    .filter((span) => span.end <= props.text.length)
    .sort((left, right) => left.start - right.start)

  const result: Segment[] = []
  let cursor = 0

  for (const span of spans) {
    if (span.start < cursor) continue
    if (span.start > cursor) {
      result.push({ key: `t-${cursor}`, text: props.text.slice(cursor, span.start) })
    }
    result.push({
      key: `a-${span.annotation.id}`,
      text: props.text.slice(span.start, span.end),
      annotation: span.annotation,
    })
    cursor = span.end
  }

  if (cursor < props.text.length) {
    result.push({ key: `t-${cursor}`, text: props.text.slice(cursor) })
  }
  return result
})

const borderClass: Record<AnnotationType, string> = {
  vocabulary: 'border-b border-dashed border-brand-400',
  phrase: 'border-b border-brand-300',
  sentence_pattern: 'border-b-2 border-info',
}

function markClass(annotation: ArticleAnnotation, active: boolean): string[] {
  return [
    'inline cursor-pointer rounded-[3px] px-0.5 [font:inherit] leading-[inherit] text-inherit',
    'transition-colors outline-none focus-visible:ring-2 focus-visible:ring-primary/40',
    borderClass[annotation.annotation_type],
    active ? 'bg-primary-light' : 'hover:bg-brand-50',
  ]
}

function handleClick(event: MouseEvent, annotation: ArticleAnnotation): void {
  // 阻止冒泡，否则会连带触发整句联动
  event.stopPropagation()
  emit('select', annotation)
}
</script>

<template>
  <span class="whitespace-pre-wrap break-words">
    <template v-for="segment in segments" :key="segment.key">
      <template v-if="!segment.annotation">{{ segment.text }}</template>

      <el-popover
        v-else
        :disabled="!inlinePopover"
        :width="336"
        trigger="click"
        placement="top"
        popper-class="annotation-popper"
        :show-arrow="true"
        :offset="8"
      >
        <template #reference>
          <button
            type="button"
            :class="markClass(segment.annotation, activeId === segment.annotation.id)"
            :aria-label="`${segment.annotation.annotation_type_label}：${segment.annotation.english_text}`"
            @click="handleClick($event, segment.annotation)"
          >
            {{ segment.text }}
          </button>
        </template>

        <AnnotationDetail :annotation="segment.annotation" />
      </el-popover>
    </template>
  </span>
</template>

<style>
/* Popover 被 teleport 到 body，必须用全局类名控制宽度，避免窄屏溢出 */
.annotation-popper {
  max-width: calc(100vw - 32px);
}

.annotation-popper .el-popover__title {
  display: none;
}
</style>
