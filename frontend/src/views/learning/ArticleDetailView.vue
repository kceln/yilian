<script setup lang="ts">
import { ArrowLeft, Close, DataLine, Reading } from '@element-plus/icons-vue'
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { useRoute } from 'vue-router'

import { articleApi } from '@/api/modules/articles'
import { ApiError } from '@/api/request'
import AnnotationDetail from '@/components/learning/AnnotationDetail.vue'
import ArticleMeta from '@/components/learning/ArticleMeta.vue'
import BilingualSentence from '@/components/learning/BilingualSentence.vue'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { ArticleAnnotation, ArticleDetail } from '@/types/article'
import { useIsMobile, useIsStacked } from '@/utils/useMediaQuery'

const route = useRoute()
const isMobile = useIsMobile()
const isStacked = useIsStacked()

const article = ref<ArticleDetail | null>(null)
const loading = ref(true)
const notFound = ref(false)
const errorMessage = ref('')

/** 联动高亮：当前句子 + 当前标注 */
const activeSentenceId = ref<number | null>(null)
const activeAnnotationId = ref<number | null>(null)
/** 移动端用底部抽屉展示解析（Popover 在窄屏容易超出屏幕） */
const sheetAnnotation = ref<ArticleAnnotation | null>(null)

const slug = computed(() => {
  const value = route.params.slug
  return Array.isArray(value) ? String(value[0] ?? '') : String(value ?? '')
})

/** 段落之间要留出明显间距，同一段落内的句子间距更紧 */
const rows = computed(() => {
  const sentences = article.value?.sentences ?? []
  return sentences.map((sentence, index) => ({
    sentence,
    newParagraph:
      index === 0 ||
      sentence.paragraph_index !== sentences[index - 1]?.paragraph_index,
  }))
})

let requestToken = 0

async function loadArticle(): Promise<void> {
  const token = ++requestToken
  loading.value = true
  notFound.value = false
  errorMessage.value = ''
  article.value = null
  activeSentenceId.value = null
  activeAnnotationId.value = null
  sheetAnnotation.value = null

  try {
    const response = await articleApi.detail(slug.value)
    if (token !== requestToken) return
    if (!response.data) {
      notFound.value = true
      return
    }
    article.value = response.data
    document.title = `${response.data.title}｜译练 CET`
  } catch (error) {
    if (token !== requestToken) return
    if (error instanceof ApiError && error.status === 404) {
      notFound.value = true
      return
    }
    errorMessage.value =
      error instanceof Error ? error.message : '加载文章失败，请稍后重试'
  } finally {
    if (token === requestToken) loading.value = false
  }
}

watch(slug, loadArticle, { immediate: true })

function toggleSentence(sentenceId: number): void {
  activeSentenceId.value =
    activeSentenceId.value === sentenceId ? null : sentenceId
}

function handleSelectAnnotation(payload: {
  annotation: ArticleAnnotation
  sentenceId: number
}): void {
  activeAnnotationId.value = payload.annotation.id
  activeSentenceId.value = payload.sentenceId
  if (isMobile.value) sheetAnnotation.value = payload.annotation
}

function closeSheet(): void {
  sheetAnnotation.value = null
}

onBeforeUnmount(() => {
  requestToken += 1
})
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <!-- 返回 -->
    <RouterLink
      to="/learning"
      class="inline-flex w-fit items-center gap-1.5 rounded-control px-1 py-1 text-caption text-muted no-underline transition-colors hover:text-primary"
    >
      <el-icon :size="14"><ArrowLeft /></el-icon>
      返回学习中心
    </RouterLink>

    <!-- 加载中 -->
    <StatePlaceholder v-if="loading" kind="loading" :rows="3" />

    <!-- 文章不存在 -->
    <StatePlaceholder
      v-else-if="notFound"
      kind="empty"
      title="文章不存在或尚未发布"
      description="该链接可能已失效，或这篇文章还未公开。"
    >
      <template #actions>
        <RouterLink to="/learning">
          <el-button type="primary">返回学习中心</el-button>
        </RouterLink>
      </template>
    </StatePlaceholder>

    <!-- 其他错误 -->
    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="文章加载失败"
      :description="errorMessage"
      @retry="loadArticle"
    />

    <!-- 正文 -->
    <template v-else-if="article">
      <header
        class="rounded-panel border border-line bg-surface p-5 shadow-card sm:p-6"
      >
        <h1 class="m-0 text-h1 font-semibold text-title sm:text-display">
          {{ article.title }}
        </h1>
        <p v-if="article.subtitle" class="mt-1.5 mb-0 text-body text-muted">
          {{ article.subtitle }}
        </p>

        <div class="mt-3">
          <ArticleMeta
            :category-label="article.category_label"
            :level-label="article.level_label"
            :level="article.level"
            :estimated-minutes="article.estimated_minutes"
            :source-type="article.source_type"
            :source-label="article.source_label"
          />
        </div>

        <p class="mt-3.5 mb-0 text-body leading-relaxed text-body">
          {{ article.summary }}
        </p>

        <!-- 来源声明：明确不是真题，避免误认 -->
        <p
          class="mt-3 mb-0 rounded-control bg-warning-soft px-3 py-2 text-caption text-warning"
        >
          {{ article.source_label }}
          <template v-if="article.source_type === 'original'">
            · 本文为平台自己编写的练习素材，未引用也未虚构任何真题信息
          </template>
          <template v-else-if="article.source_type === 'textbook'">
            · 版权归原书作者与出版方所有，仅供个人学习使用
          </template>
        </p>

        <div class="mt-3.5 flex flex-wrap items-center gap-x-4 gap-y-2 text-caption text-muted">
          <span class="inline-flex items-center gap-1">
            <el-icon :size="13"><Reading /></el-icon>
            {{ article.stats.paragraph_count }} 段 ·
            {{ article.stats.sentence_count }} 组中英对照
          </span>
          <span class="inline-flex items-center gap-1">
            <el-icon :size="13"><DataLine /></el-icon>
            {{ article.stats.annotations.total }} 处重点：词汇
            {{ article.stats.annotations.vocabulary }} · 短语
            {{ article.stats.annotations.phrase }} · 句型
            {{ article.stats.annotations.sentence_pattern }}
          </span>
        </div>
      </header>

      <!-- 图例 -->
      <div
        class="flex flex-wrap items-center gap-x-4 gap-y-2 rounded-card border border-line bg-surface px-4 py-3 text-caption text-muted"
      >
        <span class="font-medium text-title">重点标记</span>
        <span class="inline-flex items-center gap-1.5">
          <i class="inline-block h-3 w-6 border-b border-dashed border-brand-400" />
          词汇
        </span>
        <span class="inline-flex items-center gap-1.5">
          <i class="inline-block h-3 w-6 border-b border-brand-300" />
          短语
        </span>
        <span class="inline-flex items-center gap-1.5">
          <i class="inline-block h-3 w-6 border-b-2 border-info" />
          句型
        </span>
        <span class="text-body sm:ml-auto">
          点击一组句子可联动高亮，点击划线词查看解析
        </span>
      </div>

      <!-- 双语逐句 -->
      <div class="flex flex-col">
        <div
          v-for="row in rows"
          :key="row.sentence.id"
          :class="row.newParagraph ? 'mt-4 first:mt-0' : 'mt-3'"
        >
          <BilingualSentence
            :sentence="row.sentence"
            :active="activeSentenceId === row.sentence.id"
            :active-annotation-id="activeAnnotationId"
            :stacked="isStacked"
            :inline-popover="!isMobile"
            @activate="toggleSentence(row.sentence.id)"
            @select-annotation="handleSelectAnnotation"
          />
        </div>
      </div>
    </template>

    <!-- 移动端：底部抽屉展示重点解析 -->
    <Teleport to="body">
      <Transition name="sheet">
        <div
          v-if="sheetAnnotation"
          class="fixed inset-0 z-[2200] flex items-end"
          role="dialog"
          aria-modal="true"
          aria-label="重点解析"
        >
          <div class="absolute inset-0 bg-title/35" @click="closeSheet" />
          <div
            class="sheet-panel relative max-h-[80vh] w-full overflow-y-auto rounded-t-panel bg-surface px-5 pt-3 pb-[calc(20px+env(safe-area-inset-bottom))] shadow-float"
          >
            <div class="mx-auto mb-3 h-1 w-10 rounded-pill bg-line-strong" />
            <div class="mb-2 flex items-center justify-between">
              <span class="text-caption font-medium text-muted">重点解析</span>
              <button
                type="button"
                class="grid h-8 w-8 place-items-center rounded-control text-muted transition-colors hover:bg-brand-50 hover:text-primary"
                aria-label="关闭"
                @click="closeSheet"
              >
                <el-icon :size="16"><Close /></el-icon>
              </button>
            </div>
            <AnnotationDetail :annotation="sheetAnnotation" />
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<style scoped>
.sheet-enter-active,
.sheet-leave-active {
  transition: opacity 180ms ease;
}

.sheet-enter-active .sheet-panel,
.sheet-leave-active .sheet-panel {
  transition: transform 200ms ease;
}

.sheet-enter-from,
.sheet-leave-to {
  opacity: 0;
}

.sheet-enter-from .sheet-panel,
.sheet-leave-to .sheet-panel {
  transform: translateY(24px);
}
</style>
