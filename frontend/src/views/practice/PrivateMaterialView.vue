<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { Lock, WarningFilled } from '@element-plus/icons-vue'

import { practiceApi } from '@/api/modules/practice'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import QuestionCard from '@/components/practice/QuestionCard.vue'
import type { PrivateMaterialNotice, QuestionListItem } from '@/types/practice'

/**
 * 私人材料列表。
 *
 * 这批材料与公开题库在数据、接口、路由三个层面都是分开的：
 * 后端只认 `authorization_status = internal_only`，不要求发布、不要求核验，
 * 也因此永远不会出现在 `/practice/questions` 的任何查询结果里。
 * 这个页面存在的意义不是「再做一个列表」，而是把「这些东西不能公开」讲清楚。
 */
const items = ref<QuestionListItem[]>([])
const notice = ref<PrivateMaterialNotice | null>(null)
const loading = ref(true)
const errorMessage = ref('')

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await practiceApi.privateList()
    items.value = response.data?.items ?? []
    notice.value = response.data?.notice ?? null
  } catch (error) {
    items.value = []
    errorMessage.value =
      error instanceof Error ? error.message : '加载私人材料失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)

/** 按考试批次分组：同一批次的几套题放在一起才看得出「这是哪一场」 */
const groups = computed(() => {
  const buckets = new Map<string, QuestionListItem[]>()
  for (const item of items.value) {
    const key = item.exam_session ?? '未标注批次'
    const bucket = buckets.get(key)
    if (bucket) bucket.push(item)
    else buckets.set(key, [item])
  }
  return [...buckets.entries()].map(([session, list]) => ({
    session,
    year: list[0]?.exam_year ?? null,
    list,
  }))
})
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <header class="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
      <div class="min-w-0">
        <h1 class="m-0 flex items-center gap-2 text-h1 font-semibold text-title">
          <el-icon :size="20" class="text-warning"><Lock /></el-icon>
          我的材料
        </h1>
        <p class="mt-1.5 mb-0 text-[13px] text-muted">
          你提供的第三方整理真题。只在本机可见，不进入公开题库，也不对外传播。
        </p>
      </div>
      <div
        class="inline-flex shrink-0 items-center gap-1.5 self-start rounded-pill bg-warning-soft px-3 py-1.5 text-caption font-medium text-warning sm:self-auto"
      >
        <span v-if="loading">正在统计…</span>
        <span v-else>共 {{ items.length }} 道题</span>
      </div>
    </header>

    <section
      v-if="notice"
      class="flex items-start gap-2 rounded-control border border-warning/30 bg-warning-soft px-3 py-3 text-[13px] leading-relaxed text-body"
      aria-label="使用范围说明"
    >
      <el-icon class="mt-0.5 shrink-0 text-warning" :size="15">
        <WarningFilled />
      </el-icon>
      <div>
        <strong class="text-title">{{ notice.heading }}</strong>
        <p
          v-for="(line, index) in notice.paragraphs"
          :key="index"
          class="mt-1 mb-0"
        >
          {{ line }}
        </p>
      </div>
    </section>

    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="私人材料加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <StatePlaceholder
      v-else-if="items.length === 0"
      kind="empty"
      title="还没有私人材料"
      description="私人材料由本机导入，不会从公开题库流入。导入后才会显示在这里。"
    />

    <div v-else class="flex flex-col gap-5">
      <section
        v-for="group in groups"
        :key="group.session"
        :aria-label="`${group.session} 的题目`"
      >
        <h2
          class="mb-2.5 flex items-center gap-2 text-h3 font-semibold text-title"
        >
          <span>{{ group.session }}</span>
          <span
            v-if="group.year"
            class="rounded-pill bg-primary-pale px-2 py-0.5 text-caption font-normal text-muted"
          >
            标注年份 {{ group.year }}
          </span>
          <span class="text-caption font-normal text-muted">
            {{ group.list.length }} 套
          </span>
        </h2>
        <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <QuestionCard
            v-for="question in group.list"
            :key="question.id"
            :question="question"
            base-path="/practice/mine"
          />
        </div>
      </section>
    </div>
  </div>
</template>
