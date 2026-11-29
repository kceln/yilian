<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { adminApi } from '@/api/modules/admin'
import type { AdminVocabularyStats } from '@/types/admin'

const router = useRouter()

const stats = ref<AdminVocabularyStats | null>(null)
const loading = ref(true)
const errorMessage = ref('')

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    stats.value = await adminApi.stats()
  } catch (error) {
    stats.value = null
    errorMessage.value = error instanceof Error ? error.message : '加载统计失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)

const cards = [
  { key: 'total', label: '词汇总数', color: 'text-title', value: () => stats.value?.total ?? 0 },
  { key: 'word', label: '单词', color: 'text-title', value: () => stats.value?.word_count ?? 0 },
  { key: 'phrase', label: '词组', color: 'text-title', value: () => stats.value?.phrase_count ?? 0 },
  { key: 'draft', label: '草稿', color: 'text-title', value: () => stats.value?.draft ?? 0 },
  { key: 'pending', label: '待审核', color: 'text-warning', value: () => stats.value?.pending ?? 0 },
  { key: 'approved', label: '已审核', color: 'text-title', value: () => stats.value?.approved ?? 0 },
  { key: 'published', label: '已发布', color: 'text-success', value: () => stats.value?.published ?? 0 },
  { key: 'unpublished', label: '已下架', color: 'text-danger', value: () => stats.value?.unpublished ?? 0 },
  { key: 'rejected', label: '未通过', color: 'text-danger', value: () => stats.value?.rejected ?? 0 },
]
</script>

<template>
  <div class="flex flex-col gap-5">
    <header>
      <h1 class="m-0 text-h1 font-semibold text-title">内容管理后台</h1>
      <p class="mt-1.5 mb-0 text-[13px] text-muted">
        审核、编辑、发布和下架词汇，让经过审核的内容进入学习中心。
      </p>
    </header>

    <div v-if="loading" class="rounded-card border border-line bg-surface p-8 text-muted">
      加载中…
    </div>

    <div v-else-if="errorMessage" class="rounded-card border border-line bg-surface p-8">
      <p class="m-0 text-danger">{{ errorMessage }}</p>
      <el-button class="mt-3" @click="load">重试</el-button>
    </div>

    <template v-else-if="stats">
      <section class="grid grid-cols-3 gap-3 sm:grid-cols-5 lg:grid-cols-9">
        <div
          v-for="card in cards"
          :key="card.key"
          class="rounded-card border border-line bg-surface p-3 shadow-card"
        >
          <p class="m-0 text-[1.5rem] font-semibold leading-tight" :class="card.color">
            {{ card.value() }}
          </p>
          <p class="mt-1 mb-0 text-[11px] text-muted">{{ card.label }}</p>
        </div>
      </section>

      <section class="grid grid-cols-1 gap-3 sm:grid-cols-3">
        <button
          class="group flex flex-col items-start gap-1 rounded-card border border-line bg-surface p-4 text-left shadow-card transition-shadow hover:shadow-card-hover"
          @click="router.push('/admin/vocabulary?review_status=draft')"
        >
          <span class="text-h3 font-medium text-title">草稿待审核</span>
          <span class="text-caption text-muted">首批 50 词、88 原创词、380 标注转换词待整理</span>
        </button>
        <button
          class="group flex flex-col items-start gap-1 rounded-card border border-line bg-surface p-4 text-left shadow-card transition-shadow hover:shadow-card-hover"
          @click="router.push('/admin/vocabulary?review_status=pending')"
        >
          <span class="text-h3 font-medium text-title">待审核</span>
          <span class="text-caption text-muted">逐条或批量审核后发布</span>
        </button>
        <button
          class="group flex flex-col items-start gap-1 rounded-card border border-line bg-surface p-4 text-left shadow-card transition-shadow hover:shadow-card-hover"
          @click="router.push('/admin/logs')"
        >
          <span class="text-h3 font-medium text-title">审核日志</span>
          <span class="text-caption text-muted">追溯所有审核、修改、发布、下架操作</span>
        </button>
      </section>
    </template>
  </div>
</template>
