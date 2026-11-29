<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { drillApi } from '@/api/modules/drill'
import { studyApi } from '@/api/modules/study'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { WeaknessItem } from '@/types/study'

const router = useRouter()

const items = ref<WeaknessItem[]>([])
const loading = ref(true)
const errorMessage = ref('')
const starting = ref(false)

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await studyApi.weakness()
    items.value = response.data ?? []
  } catch (error) {
    items.value = []
    errorMessage.value = error instanceof Error ? error.message : '加载薄弱词汇失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)

/** 按薄弱程度生成专项练习：对当前薄弱词精确组卷 */
async function startWeaknessDrill(): Promise<void> {
  const itemIds = items.value.map((w) => w.item_id)
  if (itemIds.length === 0) return
  starting.value = true
  errorMessage.value = ''
  try {
    const response = await drillApi.start({ mode: 'mixed', item_ids: itemIds })
    const sid = response.data?.session_id
    if (sid) {
      void router.push({ path: '/drill/session', query: { id: String(sid) } })
    } else {
      errorMessage.value = '创建薄弱专项练习失败'
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '创建薄弱专项练习失败'
  } finally {
    starting.value = false
  }
}

/** 对单个薄弱词背诵 */
function recite(): void {
  void router.push('/recite')
}

const statusLabels: Record<string, string> = {
  new: '未学习',
  learning: '学习中',
  unfamiliar: '不熟悉',
  familiar: '基本掌握',
  mastered: '已掌握',
}
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <header class="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
      <div class="min-w-0">
        <h1 class="m-0 text-h1 font-semibold text-title">薄弱词汇</h1>
        <p class="mt-1.5 mb-0 text-[13px] text-muted">
          根据你的真实练习与背诵记录自动识别，按薄弱程度排序。
        </p>
      </div>
      <el-button
        type="primary"
        :loading="starting"
        :disabled="items.length === 0"
        @click="startWeaknessDrill"
      >
        薄弱词汇专项练习
      </el-button>
    </header>

    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="薄弱词汇加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <StatePlaceholder
      v-else-if="items.length === 0"
      kind="empty"
      title="暂未识别到薄弱词汇"
      description="完成练习或背诵后，系统会根据你的真实表现识别薄弱词汇。"
    >
      <template #actions>
        <el-button type="primary" @click="recite">开始背诵</el-button>
        <el-button @click="router.push('/drill')">去专项练习</el-button>
      </template>
    </StatePlaceholder>

    <section v-else class="flex flex-col gap-2">
      <p class="m-0 text-caption text-muted">共 {{ items.length }} 个薄弱词汇，按薄弱程度从高到低排列。</p>
      <RouterLink
        v-for="w in items"
        :key="w.item_id"
        :to="`/vocabulary/${w.item_id}`"
        class="flex items-center justify-between gap-3 rounded-card border border-line bg-surface px-4 py-3 shadow-card no-underline transition-shadow hover:shadow-card-hover"
      >
        <div class="min-w-0 flex-1">
          <div class="flex items-center gap-2">
            <p class="m-0 truncate text-h3 font-medium text-title">{{ w.display_text }}</p>
            <span class="shrink-0 rounded-pill bg-brand-50 px-2 py-0.5 text-[11px] text-muted">
              {{ w.item_type === 'word' ? '单词' : '词组' }}
            </span>
            <span
              class="shrink-0 rounded-pill px-2 py-0.5 text-[11px] font-medium"
              :class="w.score >= 8 ? 'bg-danger-soft text-danger' : 'bg-warning-soft text-warning'"
            >
              薄弱度 {{ w.score }}
            </span>
          </div>
          <p class="mt-0.5 mb-0 truncate text-caption text-muted">{{ w.meaning }}</p>
          <p class="mt-1 mb-0 flex flex-wrap items-center gap-x-3 gap-y-0.5 text-[11px] text-muted">
            <span>练习答错 {{ w.drill_wrong }} 次</span>
            <span>背诵不认识 {{ w.recite_forgot }} 次</span>
            <span>背诵模糊 {{ w.recite_fuzzy }} 次</span>
            <span class="font-medium text-body">{{ statusLabels[w.status] ?? w.status }}</span>
            <span v-if="w.due_at">下次复习：{{ w.due_at.slice(0, 10) }}</span>
          </p>
        </div>
        <span class="shrink-0 text-caption text-primary">查看</span>
      </RouterLink>
    </section>
  </div>
</template>
