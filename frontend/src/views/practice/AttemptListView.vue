<script setup lang="ts">
import { ArrowLeft, EditPen } from '@element-plus/icons-vue'
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { practiceApi } from '@/api/modules/practice'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { AttemptListItem, AttemptStatus } from '@/types/practice'
import { formatDateTime } from '@/utils/datetime'
import { useIsMobile } from '@/utils/useMediaQuery'

const PAGE_SIZE = 10

const route = useRoute()
const router = useRouter()
const isMobile = useIsMobile()

const attempts = ref<AttemptListItem[]>([])
const total = ref(0)
const pages = ref(0)
const page = ref(1)
const status = ref<'' | AttemptStatus>('')
const loading = ref(true)
const errorMessage = ref('')

const tabs: { key: '' | AttemptStatus; label: string }[] = [
  { key: '', label: '全部' },
  { key: 'submitted', label: '已提交' },
  { key: 'draft', label: '草稿' },
]

function readString(value: unknown): string {
  if (Array.isArray(value)) return String(value[0] ?? '')
  return typeof value === 'string' ? value : ''
}

function syncFromQuery(): void {
  const value = readString(route.query.status)
  status.value = value === 'submitted' || value === 'draft' ? value : ''
  const parsed = Number.parseInt(readString(route.query.page), 10)
  page.value = Number.isFinite(parsed) && parsed > 0 ? parsed : 1
}

function handleTab(value: '' | AttemptStatus): void {
  const query: Record<string, string> = {}
  if (value) query.status = value
  void router.push({ query })
}

function handlePageChange(value: number): void {
  const query: Record<string, string> = {}
  if (status.value) query.status = status.value
  if (value > 1) query.page = String(value)
  void router.push({ query })
}

let requestToken = 0

async function load(): Promise<void> {
  const token = ++requestToken
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await practiceApi.attempts({
      status: status.value || undefined,
      page: page.value,
      page_size: PAGE_SIZE,
    })
    if (token !== requestToken) return
    attempts.value = response.data?.items ?? []
    total.value = response.data?.total ?? 0
    pages.value = response.data?.pages ?? 0
  } catch (error) {
    if (token !== requestToken) return
    attempts.value = []
    total.value = 0
    pages.value = 0
    errorMessage.value = error instanceof Error ? error.message : '加载练习记录失败'
  } finally {
    if (token === requestToken) loading.value = false
  }
}

watch(
  () => route.query,
  () => {
    syncFromQuery()
    void load()
  },
  { immediate: true },
)

const emptyTitle = computed(() =>
  status.value === 'draft'
    ? '没有未提交的草稿'
    : status.value === 'submitted'
      ? '还没有提交过练习'
      : '还没有练习记录',
)

const emptyDescription = computed(() =>
  status.value === 'draft'
    ? '开始作答后输入内容就会自动保存为草稿，未提交前都能在这里找到。'
    : '去题库挑一道题，输入译文并提交后，记录就会出现在这里。',
)
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <div>
      <RouterLink
        to="/practice"
        class="inline-flex items-center gap-1 text-caption text-muted no-underline transition-colors hover:text-primary"
      >
        <el-icon :size="13"><ArrowLeft /></el-icon>
        返回题库
      </RouterLink>
    </div>

    <header class="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
      <div class="min-w-0">
        <h1 class="m-0 text-h1 font-semibold text-title">我的练习记录</h1>
        <p class="mt-1.5 mb-0 text-[13px] text-muted">
          每次提交都是一条独立记录，重复练习不会覆盖历史。
        </p>
      </div>
      <div
        class="inline-flex shrink-0 items-center gap-1.5 self-start rounded-pill bg-primary-light px-3 py-1.5 text-caption font-medium text-primary sm:self-auto"
      >
        <span v-if="loading">正在统计…</span>
        <span v-else>共 {{ total }} 条</span>
      </div>
    </header>

    <div class="flex flex-wrap items-center gap-2">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        type="button"
        class="rounded-pill px-3 py-1.5 text-caption transition-colors"
        :class="
          status === tab.key
            ? 'bg-primary font-medium text-white'
            : 'bg-brand-50 text-body hover:bg-brand-100 hover:text-primary'
        "
        @click="handleTab(tab.key)"
      >
        {{ tab.label }}
      </button>
    </div>

    <StatePlaceholder v-if="loading" kind="loading" :rows="3" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="练习记录加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <StatePlaceholder
      v-else-if="attempts.length === 0"
      kind="empty"
      :title="emptyTitle"
      :description="emptyDescription"
    >
      <template #actions>
        <RouterLink to="/practice/questions" class="no-underline">
          <el-button type="primary">去题库练习</el-button>
        </RouterLink>
      </template>
    </StatePlaceholder>

    <section v-else class="flex flex-col gap-2.5" aria-label="练习记录列表">
      <RouterLink
        v-for="item in attempts"
        :key="item.id"
        :to="`/practice/attempts/${item.id}`"
        class="group flex flex-col gap-2 rounded-card border border-line bg-surface p-4 no-underline shadow-card transition-all duration-200 hover:border-line-strong hover:shadow-card-hover sm:flex-row sm:items-center sm:gap-4"
      >
        <div class="min-w-0 flex-1">
          <div class="flex flex-wrap items-center gap-2">
            <h2
              class="m-0 truncate text-[14px] font-semibold text-title transition-colors group-hover:text-primary"
            >
              {{ item.question_title }}
            </h2>
            <span
              class="shrink-0 rounded-pill px-2 py-0.5 text-[11px]"
              :class="
                item.status === 'submitted'
                  ? 'bg-success-soft text-success'
                  : 'bg-warning-soft text-warning'
              "
            >
              {{ item.status_label }}
            </span>
          </div>
          <p class="m-0 mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-[11px] text-muted">
            <span class="rounded-pill bg-brand-100 px-2 py-0.5 text-brand-700">
              {{ item.exam_type_label }}
            </span>
            <span class="rounded-pill bg-brand-50 px-2 py-0.5">
              {{ item.source_type_label }}
            </span>
            <span>{{ item.topic_label }}</span>
            <span>·</span>
            <span>{{ item.answer_char_count }} 字符</span>
          </p>
        </div>

        <div class="flex shrink-0 items-center justify-between gap-3 sm:flex-col sm:items-end sm:gap-0.5">
          <span class="text-[11px] text-muted">
            {{ item.status === 'submitted' ? '提交于' : '更新于' }}
            {{ formatDateTime(item.submitted_at ?? item.updated_at) }}
          </span>
          <span class="inline-flex items-center gap-1 text-caption text-primary">
            查看详情
            <el-icon :size="13"><EditPen /></el-icon>
          </span>
        </div>
      </RouterLink>
    </section>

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

    <p class="m-0 text-[11px] leading-relaxed text-disabled">
      记录与本机浏览器的匿名标识绑定，不做账号登录；更换浏览器、设备或清除缓存后不会同步。
    </p>
  </div>
</template>
