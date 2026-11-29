<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { drillApi } from '@/api/modules/drill'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import { formatDateTime } from '@/utils/datetime'
import type { DrillHistoryItem } from '@/types/drill'

const router = useRouter()

const items = ref<DrillHistoryItem[]>([])
const loading = ref(true)
const errorMessage = ref('')
const page = ref(1)
const pageSize = 10
const total = ref(0)

const modeLabels: Record<string, string> = {
  mixed: '混合练习',
  en_to_zh: '英译中',
  zh_to_en: '中译英',
  meaning_choice: '词义辨析',
  collocation: '词组搭配',
}

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await drillApi.history({ page: page.value, page_size: pageSize })
    items.value = response.data?.items ?? []
    total.value = response.data?.total ?? 0
  } catch (error) {
    items.value = []
    errorMessage.value = error instanceof Error ? error.message : '加载历史记录失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)

function onPageChange(p: number): void {
  page.value = p
  void load()
}
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <header class="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <h1 class="m-0 text-h1 font-semibold text-title">历史练习记录</h1>
        <p class="mt-1.5 mb-0 text-[13px] text-muted">
          每次专项练习的结果，点击查看详情。
        </p>
      </div>
      <el-button type="primary" @click="router.push('/drill')">开始新练习</el-button>
    </header>

    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="历史记录加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <StatePlaceholder
      v-else-if="items.length === 0"
      kind="empty"
      title="还没有练习记录"
      description="完成一次专项练习后，结果会记录在这里。"
    />

    <template v-else>
      <section class="flex flex-col gap-2">
        <button
          v-for="item in items"
          :key="item.id"
          class="flex items-center justify-between gap-3 rounded-card border border-line bg-surface px-4 py-3 text-left shadow-card transition-shadow hover:shadow-card-hover"
          @click="router.push({ path: '/drill/result', query: { id: String(item.id) } })"
        >
          <div class="min-w-0">
            <p class="m-0 text-h3 font-medium text-title">
              {{ modeLabels[item.mode] ?? item.mode }} · {{ item.study_date }}
            </p>
            <p class="mt-0.5 mb-0 text-caption text-muted">
              {{ item.answered }}/{{ item.total }} 题 · 正确 {{ item.correct }} 题
              <template v-if="item.finished_at"> · {{ formatDateTime(item.finished_at) }}</template>
            </p>
          </div>
          <span
            class="shrink-0 rounded-pill px-2.5 py-1 text-[11px]"
            :class="
              item.status === 'completed'
                ? 'bg-primary-light text-primary'
                : 'bg-warning-soft text-warning'
            "
          >
            {{ item.status === 'completed' ? '已完成' : '进行中' }}
          </span>
        </button>
      </section>

      <div class="flex justify-center">
        <el-pagination
          layout="prev, pager, next"
          :total="total"
          :page-size="pageSize"
          :current-page="page"
          @current-change="onPageChange"
        />
      </div>
    </template>
  </div>
</template>
