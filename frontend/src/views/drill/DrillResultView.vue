<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { drillApi } from '@/api/modules/drill'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { DrillResult } from '@/types/drill'

const route = useRoute()
const router = useRouter()

const sessionId = computed(() => Number(route.query.id ?? 0))

const result = ref<DrillResult | null>(null)
const loading = ref(true)
const errorMessage = ref('')

const topicLabels: Record<string, string> = {
  traditional_culture: '中国传统文化',
  traditional_festivals: '传统节日',
  food_culture: '饮食文化',
  architecture: '建筑文化',
  history: '历史与文化遗产',
  education: '教育',
  science_technology: '科技',
  economy: '经济',
  ecology_environment: '生态环境',
  social_life: '社会生活',
}

const accuracyClass = computed(() => {
  const a = result.value?.accuracy ?? 0
  if (a >= 80) return 'text-primary'
  if (a >= 60) return 'text-warning'
  return 'text-danger'
})

// 重练错题：勾选的错词（默认全选）
const selectedWrong = ref<Set<number>>(new Set())
const retrying = ref(false)

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await drillApi.result(sessionId.value)
    result.value = response.data
    if (!response.data) throw new Error('练习结果不存在或尚未完成')
    // 默认全选错词
    const ids = (response.data.wrong_items ?? []).map((w) => w.item_id)
    selectedWrong.value = new Set(ids)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '加载结果失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)

function toggleWrong(itemId: number): void {
  const next = new Set(selectedWrong.value)
  if (next.has(itemId)) next.delete(itemId)
  else next.add(itemId)
  selectedWrong.value = next
}

const selectedCount = computed(() => selectedWrong.value.size)

/** 重新练习本次错题：按勾选的 item_ids 精确组卷，生成独立新会话 */
async function retryWrong(): Promise<void> {
  const itemIds = [...selectedWrong.value]
  if (itemIds.length === 0) return
  retrying.value = true
  errorMessage.value = ''
  try {
    const response = await drillApi.start({ mode: 'mixed', item_ids: itemIds })
    const sid = response.data?.session_id
    if (sid) {
      void router.push({ path: '/drill/session', query: { id: String(sid) } })
    } else {
      errorMessage.value = '创建重练会话失败，请重试'
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '创建重练会话失败'
  } finally {
    retrying.value = false
  }
}
</script>

<template>
  <div class="mx-auto flex w-full max-w-2xl flex-col gap-4">
    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage && !result"
      kind="error"
      title="结果加载失败"
      :description="errorMessage"
      @retry="load"
    >
      <template #actions>
        <el-button @click="router.push('/drill')">返回练习首页</el-button>
      </template>
    </StatePlaceholder>

    <template v-else-if="result">
      <header>
        <h1 class="m-0 text-h1 font-semibold text-title">练习结果</h1>
        <p class="mt-1.5 mb-0 text-[13px] text-muted">{{ result.study_date }} 完成</p>
      </header>

      <!-- 统计 -->
      <section class="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div class="rounded-card border border-line bg-surface p-4 text-center shadow-card">
          <p class="m-0 text-[1.75rem] font-semibold text-title">{{ result.total }}</p>
          <p class="mt-1 mb-0 text-caption text-muted">题量</p>
        </div>
        <div class="rounded-card border border-line bg-surface p-4 text-center shadow-card">
          <p class="m-0 text-[1.75rem] font-semibold text-primary">{{ result.correct }}</p>
          <p class="mt-1 mb-0 text-caption text-muted">正确</p>
        </div>
        <div class="rounded-card border border-line bg-surface p-4 text-center shadow-card">
          <p class="m-0 text-[1.75rem] font-semibold text-danger">{{ result.wrong }}</p>
          <p class="mt-1 mb-0 text-caption text-muted">错误</p>
        </div>
        <div class="rounded-card border border-line bg-surface p-4 text-center shadow-card">
          <p class="m-0 text-[1.75rem] font-semibold" :class="accuracyClass">
            {{ result.accuracy }}%
          </p>
          <p class="mt-1 mb-0 text-caption text-muted">正确率</p>
        </div>
      </section>

      <!-- 涉及主题 -->
      <section v-if="result.topics.length" class="rounded-card border border-line bg-surface p-5 shadow-card">
        <h2 class="m-0 text-h3 font-semibold text-title">本次涉及主题</h2>
        <div class="mt-3 flex flex-wrap gap-2">
          <span
            v-for="t in result.topics"
            :key="t"
            class="rounded-pill bg-brand-50 px-3 py-1 text-caption text-muted"
          >
            {{ topicLabels[t] ?? t }}
          </span>
        </div>
      </section>

      <!-- 错误词汇（可勾选部分重练） -->
      <section
        v-if="result.wrong_items.length"
        class="rounded-card border border-line bg-surface p-5 shadow-card"
      >
        <div class="flex items-center justify-between gap-3">
          <h2 class="m-0 text-h3 font-semibold text-title">错误词汇</h2>
          <span class="text-caption text-muted">已选 {{ selectedCount }} 个</span>
        </div>
        <ul class="mt-3 m-0 flex list-none flex-col gap-2 p-0">
          <li
            v-for="w in result.wrong_items"
            :key="w.item_id"
            class="flex items-center gap-3 rounded-control bg-danger-soft px-4 py-2.5"
          >
            <input
              type="checkbox"
              class="h-4 w-4 shrink-0 accent-primary"
              :checked="selectedWrong.has(w.item_id)"
              @change="toggleWrong(w.item_id)"
            />
            <div class="min-w-0 flex-1">
              <p class="m-0 truncate text-body font-medium text-title">{{ w.text }}</p>
              <p class="mt-0.5 mb-0 text-caption text-muted">
                你的答案：{{ w.user_answer ?? '—' }} · 正确：{{ w.correct_answer ?? '—' }}
              </p>
            </div>
            <RouterLink
              :to="`/vocabulary/${w.item_id}`"
              class="shrink-0 text-caption text-primary no-underline"
            >
              查看
            </RouterLink>
          </li>
        </ul>
      </section>

      <!-- 建议复习 -->
      <section
        v-if="result.recommend_review.length"
        class="rounded-card border border-line bg-surface p-5 shadow-card"
      >
        <h2 class="m-0 text-h3 font-semibold text-title">建议复习</h2>
        <div class="mt-3 flex flex-wrap gap-2">
          <span
            v-for="r in result.recommend_review"
            :key="r.item_id"
            class="rounded-pill border border-line-strong px-3 py-1 text-caption text-muted"
          >
            {{ r.text }}
          </span>
        </div>
      </section>

      <!-- 操作 -->
      <footer class="flex flex-wrap justify-center gap-3">
        <el-button @click="router.push('/drill')">返回练习首页</el-button>
        <el-button
          v-if="selectedCount > 0"
          type="primary"
          :loading="retrying"
          @click="retryWrong"
        >
          重新练习本次错题（{{ selectedCount }}）
        </el-button>
        <el-button @click="router.push('/drill/history')">查看历史记录</el-button>
      </footer>

      <p v-if="errorMessage && result" class="m-0 text-center text-caption text-danger">
        {{ errorMessage }}
      </p>
    </template>
  </div>
</template>
