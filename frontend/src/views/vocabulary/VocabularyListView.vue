<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { vocabularyApi } from '@/api/modules/vocabulary'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type {
  VocabularyFilterState,
  VocabularyListItem,
  VocabularyTaxonomy,
} from '@/types/vocabulary'
import { useIsMobile } from '@/utils/useMediaQuery'

const PAGE_SIZE = 12

const route = useRoute()
const router = useRouter()
const isMobile = useIsMobile()

const taxonomy = ref<VocabularyTaxonomy>({
  topics: [],
  exam_types: [],
  parts_of_speech: [],
  item_types: [],
  difficulties: [],
})
const items = ref<VocabularyListItem[]>([])
const total = ref(0)
const pages = ref(0)
const loading = ref(true)
const errorMessage = ref('')
const listRef = ref<HTMLElement | null>(null)

const filters = ref<VocabularyFilterState>({
  keyword: '',
  examType: '',
  topic: '',
  partOfSpeech: '',
  itemType: '',
  difficulty: '',
})

const page = ref(1)

function readString(value: unknown): string {
  if (Array.isArray(value)) return String(value[0] ?? '')
  return typeof value === 'string' ? value : ''
}

function syncFromQuery(): void {
  filters.value = {
    keyword: readString(route.query.keyword),
    examType: readString(route.query.exam_type),
    topic: readString(route.query.topic),
    partOfSpeech: readString(route.query.part_of_speech),
    itemType: readString(route.query.item_type),
    difficulty: readString(route.query.difficulty),
  }
  const parsed = Number.parseInt(readString(route.query.page), 10)
  page.value = Number.isFinite(parsed) && parsed > 0 ? parsed : 1
}

const QUERY_KEYS: Record<keyof VocabularyFilterState, string> = {
  keyword: 'keyword',
  examType: 'exam_type',
  topic: 'topic',
  partOfSpeech: 'part_of_speech',
  itemType: 'item_type',
  difficulty: 'difficulty',
}

function handleChange(patch: Partial<VocabularyFilterState>): void {
  const next: Record<string, string> = {}
  const merged = { ...filters.value, ...patch }
  for (const [key, value] of Object.entries(merged) as [
    keyof VocabularyFilterState,
    string,
  ][]) {
    if (value) next[QUERY_KEYS[key]] = value
  }
  void router.push({ query: next })
}

function handleReset(): void {
  void router.push({ query: {} })
}

function handlePageChange(value: number): void {
  const next: Record<string, string> = {}
  for (const [key, queryKey] of Object.entries(QUERY_KEYS) as [
    keyof VocabularyFilterState,
    string,
  ][]) {
    const text = filters.value[key]
    if (text) next[queryKey] = text
  }
  if (value > 1) next.page = String(value)
  void router.push({ query: next })
  listRef.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

let requestToken = 0

async function loadItems(): Promise<void> {
  const token = ++requestToken
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await vocabularyApi.list({
      keyword: filters.value.keyword || undefined,
      exam_type: filters.value.examType || undefined,
      topic: filters.value.topic || undefined,
      part_of_speech: filters.value.partOfSpeech || undefined,
      item_type: filters.value.itemType || undefined,
      difficulty: filters.value.difficulty || undefined,
      page: page.value,
      page_size: PAGE_SIZE,
    })
    if (token !== requestToken) return
    items.value = response.data?.items ?? []
    total.value = response.data?.total ?? 0
    pages.value = response.data?.pages ?? 0
  } catch (error) {
    if (token !== requestToken) return
    items.value = []
    total.value = 0
    pages.value = 0
    errorMessage.value = error instanceof Error ? error.message : '加载词汇列表失败'
  } finally {
    if (token === requestToken) loading.value = false
  }
}

watch(
  () => route.query,
  () => {
    syncFromQuery()
    void loadItems()
  },
  { immediate: true },
)

onMounted(async () => {
  try {
    const response = await vocabularyApi.taxonomy()
    if (response.data) taxonomy.value = response.data
  } catch {
    // 字典失败不阻塞列表
  }
})

const hasFilter = computed(
  () =>
    Boolean(filters.value.keyword) ||
    Boolean(filters.value.examType) ||
    Boolean(filters.value.topic) ||
    Boolean(filters.value.partOfSpeech) ||
    Boolean(filters.value.itemType) ||
    Boolean(filters.value.difficulty),
)

const emptyTitle = computed(() =>
  hasFilter.value ? '没有找到符合条件的词汇' : '词库正在建设中',
)

const emptyDescription = computed(() =>
  hasFilter.value
    ? '试试更换关键词，或清除考试级别、主题、词性等筛选条件。'
    : '词汇需经审核并发布后才会出现在这里。当前词库仍在整理中，暂无可浏览的词汇。',
)
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <header class="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
      <div class="min-w-0">
        <h1 class="m-0 text-h1 font-semibold text-title">重点词汇</h1>
        <p class="mt-1.5 mb-0 text-[13px] text-muted">
          浏览与搜索四六级翻译重点词汇，按级别、主题、词性筛选，点开查看释义与搭配。
        </p>
      </div>
      <div
        class="inline-flex shrink-0 items-center gap-1.5 self-start rounded-pill bg-primary-light px-3 py-1.5 text-caption font-medium text-primary sm:self-auto"
      >
        <span v-if="loading">正在统计…</span>
        <span v-else>共 {{ total }} 个词条</span>
      </div>
    </header>

    <!-- 筛选栏 -->
    <section
      class="flex flex-col gap-3 rounded-card border border-line bg-surface p-4 shadow-card"
    >
      <div class="flex flex-col gap-3 lg:flex-row lg:items-center">
        <el-input
          v-model="filters.keyword"
          clearable
          placeholder="搜索英文单词或词组"
          class="lg:max-w-xs"
          @clear="handleChange({ keyword: '' })"
          @keyup.enter="handleChange({ keyword: filters.keyword })"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>

        <div class="flex flex-wrap items-center gap-2">
          <el-select
            v-model="filters.examType"
            placeholder="考试级别"
            clearable
            class="w-28"
            @change="handleChange({ examType: filters.examType })"
          >
            <el-option
              v-for="e in taxonomy.exam_types"
              :key="e.code"
              :label="e.label"
              :value="e.code"
            />
          </el-select>

          <el-select
            v-model="filters.itemType"
            placeholder="类型"
            clearable
            class="w-24"
            @change="handleChange({ itemType: filters.itemType })"
          >
            <el-option
              v-for="t in taxonomy.item_types"
              :key="t.code"
              :label="t.label"
              :value="t.code"
            />
          </el-select>

          <el-select
            v-model="filters.partOfSpeech"
            placeholder="词性"
            clearable
            class="w-24"
            @change="handleChange({ partOfSpeech: filters.partOfSpeech })"
          >
            <el-option
              v-for="p in taxonomy.parts_of_speech"
              :key="p.code"
              :label="p.label"
              :value="p.code"
            />
          </el-select>

          <el-select
            v-model="filters.topic"
            placeholder="主题"
            clearable
            class="w-40"
            @change="handleChange({ topic: filters.topic })"
          >
            <el-option
              v-for="t in taxonomy.topics"
              :key="t.code"
              :label="t.label"
              :value="t.code"
            />
          </el-select>
        </div>
      </div>
    </section>

    <section ref="listRef" class="scroll-mt-4" aria-label="词汇列表" aria-live="polite">
      <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

      <StatePlaceholder
        v-else-if="errorMessage"
        kind="error"
        title="词汇列表加载失败"
        :description="errorMessage"
        @retry="loadItems"
      />

      <StatePlaceholder
        v-else-if="items.length === 0"
        kind="empty"
        :title="emptyTitle"
        :description="emptyDescription"
      >
        <template #actions>
          <el-button v-if="hasFilter" @click="handleReset">清除筛选条件</el-button>
        </template>
      </StatePlaceholder>

      <div v-else class="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
        <RouterLink
          v-for="item in items"
          :key="item.id"
          :to="`/vocabulary/${item.id}`"
          class="group flex flex-col gap-2 rounded-card border border-line bg-surface p-4 shadow-card no-underline transition-shadow hover:shadow-card-hover"
        >
          <div class="flex items-start justify-between gap-2">
            <div class="min-w-0">
              <p class="m-0 truncate text-h2 font-semibold text-title">
                {{ item.display_text }}
              </p>
              <p
                v-if="item.phonetic_us"
                class="mt-0.5 mb-0 text-caption text-muted"
              >
                {{ item.phonetic_us }}
              </p>
            </div>
            <span
              class="shrink-0 rounded-pill px-2 py-0.5 text-[11px] leading-none"
              :class="
                item.item_type === 'word'
                  ? 'bg-primary-light text-primary'
                  : 'bg-warning-soft text-warning'
              "
            >
              {{ item.item_type_label }}
            </span>
          </div>

          <p class="m-0 line-clamp-2 text-body text-body">{{ item.primary_meaning }}</p>

          <div class="mt-auto flex flex-wrap items-center gap-1.5 pt-1">
            <span
              v-for="label in item.exam_type_labels"
              :key="label"
              class="rounded-pill bg-brand-50 px-2 py-0.5 text-[11px] text-muted"
            >
              {{ label }}
            </span>
            <span
              v-for="label in item.topic_labels"
              :key="label"
              class="rounded-pill bg-brand-50 px-2 py-0.5 text-[11px] text-muted"
            >
              {{ label }}
            </span>
          </div>
        </RouterLink>
      </div>
    </section>

    <div
      v-if="!loading && !errorMessage && pages > 1"
      class="flex justify-center pt-1"
    >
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
