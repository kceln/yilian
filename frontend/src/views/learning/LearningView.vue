<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { articleApi } from '@/api/modules/articles'
import ArticleCard from '@/components/learning/ArticleCard.vue'
import ArticleFilters from '@/components/learning/ArticleFilters.vue'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { ArticleListItem, ArticleTaxonomy } from '@/types/article'
import { useIsMobile } from '@/utils/useMediaQuery'

/** 桌面端一行三张卡片，6 条正好两行 */
const PAGE_SIZE = 6

const route = useRoute()
const router = useRouter()
const isMobile = useIsMobile()

const taxonomy = ref<ArticleTaxonomy>({ categories: [], levels: [] })
const articles = ref<ArticleListItem[]>([])
const total = ref(0)
const pages = ref(0)
const loading = ref(true)
const errorMessage = ref('')
const listRef = ref<HTMLElement | null>(null)

/**
 * 路由 query 是筛选条件的唯一数据源。
 * 这样浏览器前进 / 后退、刷新、分享链接都能还原同一份筛选状态。
 */
function readQueryString(value: unknown): string {
  if (Array.isArray(value)) return String(value[0] ?? '')
  return typeof value === 'string' ? value : ''
}

function readQueryPage(value: unknown): number {
  const parsed = Number.parseInt(readQueryString(value), 10)
  return Number.isFinite(parsed) && parsed > 0 ? parsed : 1
}

const keyword = ref('')
const category = ref('')
const level = ref('')
const page = ref(1)

function syncFromQuery(): void {
  keyword.value = readQueryString(route.query.keyword)
  category.value = readQueryString(route.query.category)
  level.value = readQueryString(route.query.level)
  page.value = readQueryPage(route.query.page)
}

/**
 * 只写非空条件，让 URL 保持干净（默认值不落盘）。
 * 用 push 而不是 replace：每次筛选都留下一条历史记录，
 * 浏览器后退才能回到上一个筛选状态，符合用户预期。
 */
function updateQuery(patch: Record<string, string | number | undefined>): void {
  const merged: Record<string, unknown> = { ...route.query, ...patch }
  const next: Record<string, string> = {}
  for (const [key, value] of Object.entries(merged)) {
    if (value === undefined || value === null) continue
    const text = Array.isArray(value) ? String(value[0] ?? '') : String(value)
    if (text !== '') next[key] = text
  }
  void router.push({ query: next })
}

let requestToken = 0

async function loadArticles(): Promise<void> {
  const token = ++requestToken
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await articleApi.list({
      keyword: keyword.value || undefined,
      category: category.value || undefined,
      level: level.value || undefined,
      page: page.value,
      page_size: PAGE_SIZE,
    })
    if (token !== requestToken) return
    articles.value = response.data?.items ?? []
    total.value = response.data?.total ?? 0
    pages.value = response.data?.pages ?? 0
  } catch (error) {
    if (token !== requestToken) return
    // 失败时清空列表，避免把错误状态误显示成「没有文章」
    articles.value = []
    total.value = 0
    pages.value = 0
    errorMessage.value =
      error instanceof Error ? error.message : '加载文章列表失败'
  } finally {
    if (token === requestToken) loading.value = false
  }
}

watch(
  () => route.query,
  () => {
    syncFromQuery()
    void loadArticles()
  },
  { immediate: true },
)

onMounted(async () => {
  try {
    const response = await articleApi.taxonomy()
    if (response.data) taxonomy.value = response.data
  } catch {
    // 字典加载失败不阻塞列表，筛选栏退化为「全部」+ 空选项
    taxonomy.value = { categories: [], levels: [] }
  }
})

function handleSearch(value: string): void {
  updateQuery({ keyword: value, page: undefined })
}

function handleSelectCategory(code: string): void {
  updateQuery({ category: code, page: undefined })
}

function handleSelectLevel(code: string): void {
  updateQuery({ level: code, page: undefined })
}

function handleReset(): void {
  void router.push({ query: {} })
}

function handlePageChange(value: number): void {
  updateQuery({ page: value > 1 ? value : undefined })
  listRef.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

const hasFilter = computed(() => Boolean(keyword.value || category.value || level.value))

/** 空状态的文案要区分「筛选无结果」和「库里本来就没有文章」，避免误导 */
const emptyTitle = computed(() =>
  hasFilter.value ? '没有找到符合条件的文章' : '暂无已发布文章',
)
const emptyDescription = computed(() =>
  hasFilter.value
    ? '试试更换关键词，或清除分类与难度筛选后重新查看。'
    : '内容正在准备中，稍后再来看看。',
)
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <!-- 顶部区域 -->
    <header class="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
      <div class="min-w-0">
        <h1 class="m-0 text-h1 font-semibold text-title">学习中心</h1>
        <p class="mt-1.5 mb-0 text-body text-muted">
          从主题阅读开始，积累翻译词汇与表达。
        </p>
      </div>
      <div
        class="inline-flex shrink-0 items-center gap-1.5 self-start rounded-pill bg-primary-light px-3 py-1.5 text-caption font-medium text-primary sm:self-auto"
      >
        <span v-if="loading">正在统计…</span>
        <span v-else>共 {{ total }} 篇文章</span>
      </div>
    </header>

    <!-- 筛选 -->
    <ArticleFilters
      :keyword="keyword"
      :category="category"
      :level="level"
      :categories="taxonomy.categories"
      :levels="taxonomy.levels"
      @search="handleSearch"
      @select-category="handleSelectCategory"
      @select-level="handleSelectLevel"
      @reset="handleReset"
    />

    <!-- 列表 -->
    <section ref="listRef" class="scroll-mt-4" aria-label="文章列表" aria-live="polite">
      <StatePlaceholder v-if="loading" kind="loading" :rows="3" />

      <StatePlaceholder
        v-else-if="errorMessage"
        kind="error"
        title="文章列表加载失败"
        :description="errorMessage"
        @retry="loadArticles"
      />

      <StatePlaceholder
        v-else-if="articles.length === 0"
        kind="empty"
        :title="emptyTitle"
        :description="emptyDescription"
      >
        <template #actions>
          <el-button v-if="hasFilter" @click="handleReset">
            清除筛选条件
          </el-button>
        </template>
      </StatePlaceholder>

      <div v-else class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <ArticleCard
          v-for="article in articles"
          :key="article.id"
          :article="article"
        />
      </div>
    </section>

    <!-- 分页 -->
    <div v-if="!loading && !errorMessage && pages > 1" class="flex justify-center pt-1">
      <el-pagination
        background
        :current-page="page"
        :page-size="PAGE_SIZE"
        :total="total"
        :small="isMobile"
        :layout="isMobile ? 'prev, pager, next' : 'total, prev, pager, next'"
        @current-change="handlePageChange"
      />
    </div>
  </div>
</template>
