<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { practiceApi } from '@/api/modules/practice'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import PracticeFilters from '@/components/practice/PracticeFilters.vue'
import QuestionCard from '@/components/practice/QuestionCard.vue'
import type {
  PracticeTaxonomy,
  QuestionFilterState,
  QuestionListItem,
} from '@/types/practice'
import { useIsMobile } from '@/utils/useMediaQuery'

/** 桌面端两列布局，8 条正好四行 */
const PAGE_SIZE = 8

const route = useRoute()
const router = useRouter()
const isMobile = useIsMobile()

const taxonomy = ref<PracticeTaxonomy>({
  exam_types: [],
  source_types: [],
  topics: [],
  difficulties: [],
  years: [],
})
const questions = ref<QuestionListItem[]>([])
const total = ref(0)
const pages = ref(0)
const loading = ref(true)
const errorMessage = ref('')
const listRef = ref<HTMLElement | null>(null)

const filters = ref<QuestionFilterState>({
  keyword: '',
  examType: '',
  sourceType: '',
  examYear: '',
  topic: '',
  difficulty: '',
})

const page = ref(1)

/** URL 查询参数是筛选的唯一数据源，刷新与前进后退都能还原 */
function readString(value: unknown): string {
  if (Array.isArray(value)) return String(value[0] ?? '')
  return typeof value === 'string' ? value : ''
}

function syncFromQuery(): void {
  filters.value = {
    keyword: readString(route.query.keyword),
    examType: readString(route.query.exam_type),
    sourceType: readString(route.query.source_type),
    examYear: readString(route.query.exam_year),
    topic: readString(route.query.topic),
    difficulty: readString(route.query.difficulty),
  }
  const parsed = Number.parseInt(readString(route.query.page), 10)
  page.value = Number.isFinite(parsed) && parsed > 0 ? parsed : 1
}

/** 内部状态 → URL 参数名（下划线风格与后端查询参数一致） */
const QUERY_KEYS: Record<keyof QuestionFilterState, string> = {
  keyword: 'keyword',
  examType: 'exam_type',
  sourceType: 'source_type',
  examYear: 'exam_year',
  topic: 'topic',
  difficulty: 'difficulty',
}

function handleChange(patch: Partial<QuestionFilterState>): void {
  const next: Record<string, string> = {}
  const merged = { ...filters.value, ...patch }

  for (const [key, value] of Object.entries(merged) as [
    keyof QuestionFilterState,
    string,
  ][]) {
    if (value) next[QUERY_KEYS[key]] = value
  }
  // 任何筛选变化都回到第一页
  void router.push({ query: next })
}

function handleReset(): void {
  void router.push({ query: {} })
}

function handlePageChange(value: number): void {
  const next: Record<string, string> = {}
  for (const [key, queryKey] of Object.entries(QUERY_KEYS) as [
    keyof QuestionFilterState,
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

async function loadQuestions(): Promise<void> {
  const token = ++requestToken
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await practiceApi.list({
      keyword: filters.value.keyword || undefined,
      exam_type: filters.value.examType || undefined,
      source_type: filters.value.sourceType || undefined,
      exam_year: filters.value.examYear ? Number(filters.value.examYear) : undefined,
      topic: filters.value.topic || undefined,
      difficulty: filters.value.difficulty || undefined,
      page: page.value,
      page_size: PAGE_SIZE,
    })
    if (token !== requestToken) return
    questions.value = response.data?.items ?? []
    total.value = response.data?.total ?? 0
    pages.value = response.data?.pages ?? 0
  } catch (error) {
    if (token !== requestToken) return
    questions.value = []
    total.value = 0
    pages.value = 0
    errorMessage.value = error instanceof Error ? error.message : '加载题目列表失败'
  } finally {
    if (token === requestToken) loading.value = false
  }
}

watch(
  () => route.query,
  () => {
    syncFromQuery()
    void loadQuestions()
  },
  { immediate: true },
)

onMounted(async () => {
  try {
    const response = await practiceApi.taxonomy()
    if (response.data) taxonomy.value = response.data
  } catch {
    // 字典失败不阻塞列表，筛选栏退化为空选项
  }
})

const hasFilter = computed(
  () =>
    Boolean(filters.value.keyword) ||
    Boolean(filters.value.examType) ||
    Boolean(filters.value.sourceType) ||
    Boolean(filters.value.examYear) ||
    Boolean(filters.value.topic) ||
    Boolean(filters.value.difficulty),
)

/** 真题列表为空是最容易被误解的状态，单独给出解释 */
const emptyTitle = computed(() => {
  if (filters.value.sourceType === 'past_exam') return '暂无已核验的历年真题'
  if (hasFilter.value) return '没有找到符合条件的题目'
  return '题库暂无题目'
})

const emptyDescription = computed(() => {
  if (filters.value.sourceType === 'past_exam') {
    return '真题必须提供年份、批次与可核对的来源，核验通过并确认授权后才会出现在这里；平台不会用自编题目冒充真题。可以先从原创模拟题开始练习。'
  }
  if (hasFilter.value) return '试试更换关键词，或清除考试类型、来源、主题等筛选条件。'
  return '题目正在准备中，稍后再来看看。'
})
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <header class="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
      <div class="min-w-0">
        <h1 class="m-0 text-h1 font-semibold text-title">题目列表</h1>
        <p class="mt-1.5 mb-0 text-[13px] text-muted">
          按考试类型、来源、主题与难度筛选，点开即可开始整段翻译练习。
        </p>
      </div>
      <div
        class="inline-flex shrink-0 items-center gap-1.5 self-start rounded-pill bg-primary-light px-3 py-1.5 text-caption font-medium text-primary sm:self-auto"
      >
        <span v-if="loading">正在统计…</span>
        <span v-else>共 {{ total }} 道题</span>
      </div>
    </header>

    <PracticeFilters
      :filters="filters"
      :taxonomy="taxonomy"
      @change="handleChange"
      @reset="handleReset"
    />

    <section ref="listRef" class="scroll-mt-4" aria-label="题目列表" aria-live="polite">
      <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

      <StatePlaceholder
        v-else-if="errorMessage"
        kind="error"
        title="题目列表加载失败"
        :description="errorMessage"
        @retry="loadQuestions"
      />

      <StatePlaceholder
        v-else-if="questions.length === 0"
        kind="empty"
        :title="emptyTitle"
        :description="emptyDescription"
      >
        <template #actions>
          <el-button v-if="hasFilter" @click="handleReset">清除筛选条件</el-button>
          <RouterLink
            v-if="filters.sourceType === 'past_exam'"
            to="/practice/questions?source_type=mock"
            class="no-underline"
          >
            <el-button type="primary">去看原创模拟题</el-button>
          </RouterLink>
        </template>
      </StatePlaceholder>

      <div v-else class="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <QuestionCard
          v-for="question in questions"
          :key="question.id"
          :question="question"
        />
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
