<script setup lang="ts">
import { onMounted, ref } from 'vue'

import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { VocabularyListBucket, WrongBookItem } from '@/types/study'

interface ListItem {
  item_id: number
  display_text: string
  item_type: string
  status: string
  status_label: string
  step: number
  wrong_count: number
  due_date: string | null
  last_wrong_at: string | null
}

const props = withDefaults(
  defineProps<{
    title: string
    description: string
    load: () => Promise<{ data: (VocabularyListBucket | WrongBookItem)[] | null }>
    emptyText?: string
    /** 是否显示「错词次数」列（错词本专用） */
    showWrongCount?: boolean
  }>(),
  { emptyText: '暂无数据', showWrongCount: false },
)

const items = ref<ListItem[]>([])
const loading = ref(true)
const errorMessage = ref('')

async function loadData(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await props.load()
    items.value = (response.data ?? []) as unknown as ListItem[]
  } catch (error) {
    items.value = []
    errorMessage.value = error instanceof Error ? error.message : '加载失败'
  } finally {
    loading.value = false
  }
}

onMounted(loadData)
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <header>
      <h1 class="m-0 text-h1 font-semibold text-title">{{ title }}</h1>
      <p class="mt-1.5 mb-0 text-[13px] text-muted">{{ description }}</p>
    </header>

    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      :title="`${title}加载失败`"
      :description="errorMessage"
      @retry="loadData"
    />

    <StatePlaceholder
      v-else-if="items.length === 0"
      kind="empty"
      :title="emptyText"
      description="完成背诵或复习后，相应的词会出现在这里。"
    />

    <section v-else class="flex flex-col gap-2">
      <RouterLink
        v-for="item in items"
        :key="item.item_id"
        :to="`/vocabulary/${item.item_id}`"
        class="flex items-center justify-between gap-3 rounded-card border border-line bg-surface px-4 py-3 shadow-card no-underline transition-shadow hover:shadow-card-hover"
      >
        <div class="min-w-0">
          <p class="m-0 truncate text-h3 font-medium text-title">{{ item.display_text }}</p>
          <p class="mt-0.5 mb-0 text-caption text-muted">
            {{ item.status_label }}
            <template v-if="item.due_date"> · {{ item.due_date }} 到期</template>
            <template v-if="showWrongCount && item.wrong_count"> · 答错 {{ item.wrong_count }} 次</template>
          </p>
        </div>
        <span
          class="shrink-0 rounded-pill bg-brand-50 px-2 py-0.5 text-[11px] text-muted"
        >
          {{ item.item_type === 'word' ? '单词' : '词组' }}
        </span>
      </RouterLink>
    </section>
  </div>
</template>
