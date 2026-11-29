<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { adminApi } from '@/api/modules/admin'
import { SOURCE_KIND_LABELS } from '@/constants/admin'
import type { AdminSource } from '@/types/admin'

const loading = ref(true)
const errorMessage = ref('')
const sources = ref<AdminSource[]>([])

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    sources.value = await adminApi.sources()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '加载失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)

const VERIFY_LABELS: Record<string, string> = {
  pending: '待核验',
  verified: '已核验',
  rejected: '未通过',
}
const AUTH_LABELS: Record<string, string> = {
  pending: '待确认',
  authorized: '已授权',
  unauthorized: '未授权',
  internal_only: '仅内部使用',
}
</script>

<template>
  <div class="flex flex-col gap-4">
    <header>
      <h1 class="m-0 text-h1 font-semibold text-title">来源管理</h1>
      <p class="mt-1.5 mb-0 text-[13px] text-muted">
        查看词汇内容的来源、授权与核验状态（本阶段只读，不开放编辑）。
      </p>
    </header>

    <div v-if="loading" class="rounded-card border border-line bg-surface p-8 text-muted">
      加载中…
    </div>
    <div v-else-if="errorMessage" class="rounded-card border border-line bg-surface p-8">
      <p class="m-0 text-danger">{{ errorMessage }}</p>
      <el-button class="mt-3" @click="load">重试</el-button>
    </div>
    <div v-else class="rounded-card border border-line bg-surface shadow-card">
      <el-table :data="sources" class="w-full">
        <el-table-column label="名称" min-width="200">
          <template #default="{ row }">{{ row.name }}</template>
        </el-table-column>
        <el-table-column label="来源类别" width="120">
          <template #default="{ row }">{{ SOURCE_KIND_LABELS[row.kind] ?? row.kind }}</template>
        </el-table-column>
        <el-table-column label="核验状态" width="100">
          <template #default="{ row }">{{ VERIFY_LABELS[row.verification_status] ?? row.verification_status }}</template>
        </el-table-column>
        <el-table-column label="授权状态" width="120">
          <template #default="{ row }">{{ AUTH_LABELS[row.authorization_status] ?? row.authorization_status }}</template>
        </el-table-column>
        <el-table-column label="启用" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
              {{ row.is_active ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="词条数" width="90">
          <template #default="{ row }">{{ row.item_count }}</template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>
