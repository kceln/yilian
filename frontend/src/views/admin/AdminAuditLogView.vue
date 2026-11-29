<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'

import { adminApi } from '@/api/modules/admin'
import { AUDIT_ACTION_LABELS } from '@/constants/admin'
import type { AdminAuditLog } from '@/types/admin'

const loading = ref(true)
const errorMessage = ref('')
const logs = ref<AdminAuditLog[]>([])
const total = ref(0)

const query = reactive({ item_id: undefined as number | undefined, page: 1, page_size: 20 })

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const data = await adminApi.auditLogs({
      item_id: query.item_id,
      page: query.page,
      page_size: query.page_size,
    })
    logs.value = data.items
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

function formatTime(iso: string): string {
  const d = new Date(iso)
  return d.toLocaleString('zh-CN', { hour12: false })
}

function actionLabel(action: string): string {
  return AUDIT_ACTION_LABELS[action] ?? action
}

onMounted(load)
</script>

<template>
  <div class="flex flex-col gap-4">
    <header>
      <h1 class="m-0 text-h1 font-semibold text-title">审核日志</h1>
      <p class="mt-1.5 mb-0 text-[13px] text-muted">
        所有审核、修改、发布、下架操作都可追溯（含操作人与时间）。
      </p>
    </header>

    <div class="rounded-card border border-line bg-surface p-4 shadow-card">
      <div class="flex gap-2">
        <el-input
          v-model="query.item_id"
          type="number"
          placeholder="按词条 ID 过滤（可选）"
          class="w-48"
          clearable
          @keyup.enter="search"
        />
        <el-button type="primary" @click="search">查询</el-button>
      </div>
    </div>

    <div v-if="loading" class="rounded-card border border-line bg-surface p-8 text-muted">
      加载中…
    </div>
    <div v-else-if="errorMessage" class="rounded-card border border-line bg-surface p-8">
      <p class="m-0 text-danger">{{ errorMessage }}</p>
      <el-button class="mt-3" @click="load">重试</el-button>
    </div>
    <div v-else class="rounded-card border border-line bg-surface shadow-card">
      <el-table :data="logs" class="w-full">
        <el-table-column label="时间" width="180">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作人" width="120">
          <template #default="{ row }">{{ row.admin_username }}</template>
        </el-table-column>
        <el-table-column label="动作" width="120">
          <template #default="{ row }">{{ actionLabel(row.action) }}</template>
        </el-table-column>
        <el-table-column label="词条 ID" width="90">
          <template #default="{ row }">{{ row.item_id ?? '—' }}</template>
        </el-table-column>
        <el-table-column label="备注" min-width="160">
          <template #default="{ row }">{{ row.note ?? '—' }}</template>
        </el-table-column>
        <el-table-column label="变更后快照" min-width="220">
          <template #default="{ row }">
            <span class="text-caption text-muted">{{ row.after_snapshot ?? '—' }}</span>
          </template>
        </el-table-column>
      </el-table>

      <div class="flex justify-end p-4">
        <el-pagination
          v-model:current-page="query.page"
          v-model:page-size="query.page_size"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @current-change="load"
          @size-change="search"
        />
      </div>
    </div>
  </div>
</template>
