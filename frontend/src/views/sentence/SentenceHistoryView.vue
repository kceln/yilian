<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { sentenceApi } from '@/api/modules/sentence'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import { formatDateTime } from '@/utils/datetime'
import type { SentenceDirection, SentenceSessionListItem } from '@/types/sentence'

const router = useRouter()

const items = ref<SentenceSessionListItem[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const loading = ref(true)
const errorMessage = ref('')

// 记录正在重练的会话 id，用于按钮 loading 状态与防止重复点击
const retryingId = ref<number | null>(null)

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await sentenceApi.history({ page: page.value, page_size: pageSize })
    items.value = response.data?.items ?? []
    total.value = response.data?.total ?? 0
  } catch (error) {
    items.value = []
    errorMessage.value = error instanceof Error ? error.message : '加载历史记录失败'
  } finally {
    loading.value = false
  }
}

/** 判断一条历史记录是否可重练：必须保存了句子 id 列表。 */
function canRetry(item: SentenceSessionListItem): boolean {
  return Array.isArray(item.sentence_ids) && item.sentence_ids.length > 0
}

async function retry(item: SentenceSessionListItem): Promise<void> {
  if (!canRetry(item) || retryingId.value !== null) return
  retryingId.value = item.session_id
  try {
    const direction = item.direction === 'en_to_zh' ? 'en_to_zh' : 'zh_to_en'
    const response = await sentenceApi.start({
      direction: direction as SentenceDirection,
      // 保留原会话的出题顺序；历史未保存时退回到随机，不虚构配置
      mode: item.mode === 'sequential' ? 'sequential' : 'random',
      sentence_ids: item.sentence_ids,
    })
    const sessionId = response.data?.session_id
    if (sessionId) {
      void router.push({ path: '/sentence/session', query: { id: String(sessionId) } })
    } else {
      ElMessage.error('重新练习失败，请稍后重试')
    }
  } catch (error) {
    // 句子全部不可用等后端 409 / 404 情况
    ElMessage.error(error instanceof Error ? error.message : '重新练习失败，该组句子当前不可用')
  } finally {
    retryingId.value = null
  }
}

onMounted(load)
</script>

<template>
  <div class="mx-auto flex w-full max-w-3xl flex-col gap-4 sm:gap-5">
    <header>
      <h1 class="m-0 text-h1 font-semibold text-title">句子练习历史</h1>
      <p class="mt-1.5 mb-0 text-[13px] text-muted">查看每次句子练习的完成情况，可重新练习。</p>
    </header>

    <StatePlaceholder v-if="loading" kind="loading" :rows="3" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <StatePlaceholder
      v-else-if="!items.length"
      kind="empty"
      title="暂无练习记录"
      description="还没有句子练习记录，去练习一组吧。"
    >
      <template #actions>
        <el-button type="primary" @click="router.push('/sentence')">去练习</el-button>
      </template>
    </StatePlaceholder>

    <template v-else>
      <section class="flex flex-col gap-3">
        <div
          v-for="item in items"
          :key="item.session_id"
          class="flex flex-col gap-2 rounded-card border border-line bg-surface p-4 shadow-card sm:flex-row sm:items-center sm:justify-between"
        >
          <div class="min-w-0">
            <p class="m-0 flex items-center gap-2 text-body font-medium text-title">
              {{ item.direction === 'en_to_zh' ? '英译中' : '中译英' }}
              <span
                class="rounded-pill px-2 py-0.5 text-[11px]"
                :class="
                  item.status === 'completed'
                    ? 'bg-primary-pale text-primary'
                    : item.status === 'in_progress'
                      ? 'bg-brand-50 text-muted'
                      : 'bg-danger-soft text-danger'
                "
              >
                {{
                  item.status === 'completed'
                    ? '已完成'
                    : item.status === 'in_progress'
                      ? '进行中'
                      : '已放弃'
                }}
              </span>
            </p>
            <p class="mt-1 mb-0 text-caption text-muted">
              {{ formatDateTime(item.created_at) }} · 已完成 {{ item.answered }}/{{ item.total }}
            </p>
          </div>
          <div class="flex shrink-0 gap-2">
            <el-button
              v-if="item.answered > 0"
              size="small"
              @click="router.push({ path: '/sentence/result', query: { id: String(item.session_id) } })"
            >
              查看结果
            </el-button>
            <el-button
              v-if="item.status === 'in_progress'"
              size="small"
              type="primary"
              @click="router.push({ path: '/sentence/session', query: { id: String(item.session_id) } })"
            >
              继续练习
            </el-button>
            <el-button
              v-if="canRetry(item)"
              size="small"
              type="primary"
              plain
              :loading="retryingId === item.session_id"
              @click="retry(item)"
            >
              重新练习
            </el-button>
          </div>
        </div>
      </section>

      <el-pagination
        v-if="total > pageSize"
        class="self-center"
        layout="prev, pager, next"
        :total="total"
        :page-size="pageSize"
        :current-page="page"
        @current-change="(p: number) => { page = p; void load() }"
      />
    </template>
  </div>
</template>
