<script setup lang="ts">
import { Reading } from '@element-plus/icons-vue'
import { computed } from 'vue'

import AnnotationHighlight from './AnnotationHighlight.vue'
import type { ArticleAnnotation, ArticleSentence } from '@/types/article'

const props = defineProps<{
  sentence: ArticleSentence
  /** 是否处于联动高亮状态 */
  active: boolean
  /** 当前选中的标注 id */
  activeAnnotationId: number | null
  /** true：中英文上下排列（手机 / 平板竖屏） */
  stacked: boolean
  /** true：标注使用 Popover；false：交给父级底部抽屉 */
  inlinePopover: boolean
}>()

const emit = defineEmits<{
  (e: 'activate'): void
  (e: 'select-annotation', payload: { annotation: ArticleAnnotation; sentenceId: number }): void
}>()

const paragraphNo = computed(() => props.sentence.paragraph_index + 1)
const sentenceNo = computed(() => props.sentence.sentence_index + 1)
const annotationCount = computed(() => props.sentence.annotations.length)

function handleSelect(annotation: ArticleAnnotation): void {
  emit('select-annotation', { annotation, sentenceId: props.sentence.id })
}
</script>

<template>
  <article
    class="rounded-card border bg-surface p-4 transition-all duration-200 sm:p-5"
    :class="
      active
        ? 'border-primary/40 bg-primary-pale shadow-card'
        : 'border-line hover:border-line-strong'
    "
  >
    <header class="flex flex-wrap items-center justify-between gap-2 pb-2.5">
      <div class="flex flex-wrap items-center gap-2">
        <span class="rounded-pill bg-brand-50 px-2 py-0.5 text-[11px] text-muted">
          第 {{ paragraphNo }} 段 · 第 {{ sentenceNo }} 句
        </span>
        <span v-if="annotationCount" class="text-[11px] text-muted">
          {{ annotationCount }} 处重点
        </span>
      </div>
      <span
        v-if="active"
        class="rounded-pill bg-primary-light px-2 py-0.5 text-[11px] font-medium text-primary"
      >
        中英联动中
      </span>
      <span v-else class="text-[11px] text-disabled">点击可联动高亮</span>
    </header>

    <!-- 点击整组句子：两侧同时进入高亮 -->
    <div
      class="grid cursor-pointer gap-2.5 rounded-control outline-none focus-visible:ring-2 focus-visible:ring-primary/30"
      :class="stacked ? '' : 'lg:grid-cols-2 lg:gap-4'"
      role="group"
      tabindex="0"
      :aria-label="`第 ${paragraphNo} 段第 ${sentenceNo} 句，点击可联动高亮中英文对照`"
      @click="emit('activate')"
      @keydown.enter.prevent="emit('activate')"
      @keydown.space.prevent="emit('activate')"
    >
      <!-- 中文 -->
      <div
        class="rounded-control px-3.5 py-3 transition-colors"
        :class="active ? 'bg-white/80' : 'bg-brand-50/60'"
      >
        <p class="m-0 text-[10px] font-medium tracking-widest text-muted">中文</p>
        <p class="mt-1 mb-0 text-[15px] leading-[1.95] text-title">
          <AnnotationHighlight
            :text="sentence.chinese_text"
            :annotations="sentence.annotations"
            language="zh"
            :active-id="activeAnnotationId"
            :inline-popover="inlinePopover"
            @select="handleSelect"
          />
        </p>
      </div>

      <!-- English -->
      <div
        class="rounded-control px-3.5 py-3 transition-colors"
        :class="active ? 'bg-white/80' : 'bg-brand-50/40'"
      >
        <p class="m-0 text-[10px] font-medium tracking-widest text-muted">English</p>
        <p class="mt-1 mb-0 text-[15px] leading-[1.8] text-body">
          <AnnotationHighlight
            :text="sentence.english_text"
            :annotations="sentence.annotations"
            language="en"
            :active-id="activeAnnotationId"
            :inline-popover="inlinePopover"
            @select="handleSelect"
          />
        </p>
      </div>
    </div>

    <!-- 翻译思路 -->
    <div class="mt-3 flex gap-2 rounded-control border border-line bg-page px-3 py-2.5">
      <el-icon :size="14" class="mt-0.5 shrink-0 text-primary">
        <Reading />
      </el-icon>
      <div class="min-w-0">
        <p class="m-0 text-[11px] font-medium tracking-wide text-muted">翻译思路</p>
        <p
          class="mt-0.5 mb-0 text-caption leading-relaxed"
          :class="sentence.explanation ? 'text-body' : 'text-disabled'"
        >
          {{ sentence.explanation || '本句暂无翻译思路解析。' }}
        </p>
      </div>
    </div>
  </article>
</template>
