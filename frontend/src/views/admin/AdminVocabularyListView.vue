<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'

import { adminApi } from '@/api/modules/admin'
import {
  DIFFICULTY_LABELS,
  EXAM_TYPE_LABELS,
  ITEM_TYPE_LABELS,
  REVIEW_STATUS_LABELS,
  REVIEW_STATUS_TAG,
  TOPIC_LABELS,
} from '@/constants/admin'
import type { AdminVocabularyListItem } from '@/types/admin'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const errorMessage = ref('')
const items = ref<AdminVocabularyListItem[]>([])
const total = ref(0)

const query = reactive({
  keyword: '',
  item_type: '',
  topic: '',
  exam_type: '',
  review_status: '',
  published_state: '',
  page: 1,
  page_size: 20,
})

// 从 URL query 初始化筛选（用于侧边栏「待审核/已发布/已下架」快捷入口）
function initFromRoute(): void {
  const rs = route.query.review_status as string | undefined
  const ps = route.query.published_state as string | undefined
  if (rs) query.review_status = rs
  if (ps) query.published_state = ps
}

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const data = await adminApi.list({
      keyword: query.keyword || undefined,
      item_type: query.item_type || undefined,
      topic: query.topic || undefined,
      exam_type: query.exam_type || undefined,
      review_status: query.review_status || undefined,
      published_state: query.published_state || undefined,
      page: query.page,
      page_size: query.page_size,
    })
    items.value = data.items
    total.value = data.total
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '加载失败'
  } finally {
    loading.value = false
  }
}

function search(): void {
  query.page = 1
  void load()
}

function reset(): void {
  query.keyword = ''
  query.item_type = ''
  query.topic = ''
  query.exam_type = ''
  query.review_status = ''
  query.published_state = ''
  query.page = 1
  void load()
}

// 多选批量发布
const selectedIds = ref<number[]>([])
function onSelectionChange(rows: AdminVocabularyListItem[]): void {
  selectedIds.value = rows.map((r) => r.id)
}

const selectedCount = computed(() => selectedIds.value.length)

async function batchPublishSelected(): Promise<void> {
  if (selectedCount.value === 0) {
    ElMessage.warning('请先勾选要发布的词条')
    return
  }
  try {
    await ElMessageBox.confirm(
      `即将发布 ${selectedCount.value} 个词条。请确认这些词条已经过人工审核，内容准确无误。`,
      '批量发布确认',
      { confirmButtonText: '确认发布', cancelButtonText: '取消', type: 'warning' },
    )
  } catch {
    return
  }
  const result = await adminApi.batchPublish(selectedIds.value, '批量发布')
  ElMessage.success(`已发布 ${result.published} 个词条`)
  selectedIds.value = []
  await load()
}

async function singleAction(
  item: AdminVocabularyListItem,
  action: 'publish' | 'reject' | 'unpublish' | 'markReview' | 'approve',
): Promise<void> {
  const actionText: Record<string, string> = {
    publish: '通过并发布',
    approve: '通过审核',
    reject: '退回修改',
    unpublish: '下架',
    markReview: '标记待复核',
  }
  try {
    await ElMessageBox.confirm(
      `确定对「${item.display_text}」执行「${actionText[action]}」吗？`,
      '操作确认',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' },
    )
  } catch {
    return
  }
  try {
    if (action === 'publish') await adminApi.publish(item.id)
    else if (action === 'approve') await adminApi.approve(item.id)
    else if (action === 'reject') await adminApi.reject(item.id)
    else if (action === 'unpublish') await adminApi.unpublish(item.id)
    else if (action === 'markReview') await adminApi.markReview(item.id)
    ElMessage.success('操作成功')
    await load()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '操作失败')
  }
}

function openEdit(item: AdminVocabularyListItem): void {
  router.push(`/admin/vocabulary/${item.id}`)
}
const topicOptions = Object.entries(TOPIC_LABELS).map(([value, label]) => ({ value, label }))
const examOptions = Object.entries(EXAM_TYPE_LABELS).map(([value, label]) => ({ value, label }))
const reviewOptions = Object.entries(REVIEW_STATUS_LABELS).map(([value, label]) => ({ value, label }))
const publishedOptions = [
  { value: 'published', label: '已发布' },
  { value: 'unpublished', label: '已下架' },
  { value: 'never', label: '未发布' },
]

function statusTag(status: string): 'primary' | 'success' | 'warning' | 'info' | 'danger' {
  return (REVIEW_STATUS_TAG[status] as 'primary' | 'success' | 'warning' | 'info' | 'danger') ?? 'info'
}

function statusLabel(status: string): string {
  return REVIEW_STATUS_LABELS[status] ?? status
}

function topicsText(item: AdminVocabularyListItem): string {
  return item.topics.map((t) => TOPIC_LABELS[t] ?? t).join('、')
}

function examsText(item: AdminVocabularyListItem): string {
  return item.exam_types.map((e) => EXAM_TYPE_LABELS[e] ?? e).join('、')
}
onMounted(() => {
  initFromRoute()
  void load()
})
</script>

<template>
  <div class="flex flex-col gap-4">
    <header class="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <h1 class="m-0 text-h1 font-semibold text-title">词汇管理</h1>
        <p class="mt-1.5 mb-0 text-[13px] text-muted">
          共 {{ total }} 条。审核、编辑、发布和下架词汇。
        </p>
      </div>
      <el-button
        type="primary"
        :disabled="selectedCount === 0"
        @click="batchPublishSelected"
      >
        批量发布（已选 {{ selectedCount }} 条）
      </el-button>
    </header>

    <!-- 筛选栏 -->
    <div class="rounded-card border border-line bg-surface p-4 shadow-card">
      <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-6">
        <el-input
          v-model="query.keyword"
          placeholder="关键词搜索"
          clearable
          @keyup.enter="search"
          @clear="search"
        />
        <el-select v-model="query.item_type" placeholder="类型" clearable @change="search">
          <el-option
            v-for="(label, value) in ITEM_TYPE_LABELS"
            :key="value"
            :value="value"
            :label="label"
          />
        </el-select>
        <el-select v-model="query.topic" placeholder="主题" clearable filterable @change="search">
          <el-option v-for="o in topicOptions" :key="o.value" :value="o.value" :label="o.label" />
        </el-select>
        <el-select v-model="query.exam_type" placeholder="级别" clearable @change="search">
          <el-option v-for="o in examOptions" :key="o.value" :value="o.value" :label="o.label" />
        </el-select>
        <el-select v-model="query.review_status" placeholder="审核状态" clearable @change="search">
          <el-option v-for="o in reviewOptions" :key="o.value" :value="o.value" :label="o.label" />
        </el-select>
        <el-select v-model="query.published_state" placeholder="发布状态" clearable @change="search">
          <el-option v-for="o in publishedOptions" :key="o.value" :value="o.value" :label="o.label" />
        </el-select>
      </div>
      <div class="mt-3 flex gap-2">
        <el-button type="primary" @click="search">搜索</el-button>
        <el-button @click="reset">重置</el-button>
      </div>
    </div>

    <!-- 列表 -->
    <div v-if="loading" class="rounded-card border border-line bg-surface p-8 text-muted">
      加载中…
    </div>
    <div v-else-if="errorMessage" class="rounded-card border border-line bg-surface p-8">
      <p class="m-0 text-danger">{{ errorMessage }}</p>
      <el-button class="mt-3" @click="load">重试</el-button>
    </div>
    <div v-else class="rounded-card border border-line bg-surface shadow-card">
      <el-table
        :data="items"
        class="w-full"
        @selection-change="onSelectionChange"
      >
        <el-table-column type="selection" width="48" />
        <el-table-column label="词条" min-width="160">
          <template #default="{ row }">
            <div>
              <div class="font-medium text-title">{{ row.display_text }}</div>
              <div class="text-caption text-muted">
                {{ ITEM_TYPE_LABELS[row.item_type] ?? row.item_type }}
                · {{ DIFFICULTY_LABELS[row.difficulty] ?? row.difficulty }}
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="主题" min-width="160">
          <template #default="{ row }">
            <span class="text-caption text-body">{{ topicsText(row as AdminVocabularyListItem) || '—' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="级别" min-width="90">
          <template #default="{ row }">
            <span class="text-caption text-body">{{ examsText(row as AdminVocabularyListItem) || '—' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="审核状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusTag(row.review_status)" size="small">
              {{ statusLabel(row.review_status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="发布" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_published ? 'success' : 'info'" size="small">
              {{ row.is_published ? '已发布' : '未发布' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-button size="small" text type="primary" @click="openEdit(row as AdminVocabularyListItem)">编辑</el-button>
            <el-button
              v-if="!row.is_published"
              size="small"
              text
              type="success"
              @click="singleAction(row as AdminVocabularyListItem, 'publish')"
            >
              发布
            </el-button>
            <el-button
              v-else
              size="small"
              text
              type="danger"
              @click="singleAction(row as AdminVocabularyListItem, 'unpublish')"
            >
              下架
            </el-button>
            <el-button
              v-if="row.review_status !== 'rejected' && !row.is_published"
              size="small"
              text
              type="warning"
              @click="singleAction(row as AdminVocabularyListItem, 'reject')"
            >
              退回
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="flex justify-end p-4">
        <el-pagination
          v-model:current-page="query.page"
          v-model:page-size="query.page_size"
          :total="total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          @current-change="load"
          @size-change="search"
        />
      </div>
    </div>
  </div>
</template>
