<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

import { systemApi } from '@/api/modules/system'
import StatusCard from '@/components/StatusCard.vue'
import { useAppStore } from '@/stores/app'
import type { HealthData, ProjectInfo } from '@/types/api'

const appStore = useAppStore()

const loading = ref(false)
const errorMessage = ref('')
const health = ref<HealthData | null>(null)
const project = ref<ProjectInfo | null>(null)
const lastCheckedAt = ref('')

const backendOnline = computed(() => health.value?.status === 'healthy')
const databaseConnected = computed(
  () => project.value?.database.connected === true,
)

async function checkAll(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const [healthRes, infoRes] = await Promise.all([
      systemApi.health(),
      systemApi.info(),
    ])
    health.value = healthRes.data
    project.value = infoRes.data
    appStore.setBackendOnline(true)
    lastCheckedAt.value = new Date().toLocaleTimeString('zh-CN')
  } catch (error) {
    health.value = null
    project.value = null
    appStore.setBackendOnline(false)
    errorMessage.value =
      error instanceof Error ? error.message : '检测失败，请查看后端日志'
  } finally {
    loading.value = false
  }
}

onMounted(checkAll)
</script>

<template>
  <div class="flex flex-col gap-6">
    <!-- 页头 -->
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="m-0 text-2xl font-semibold tracking-tight text-slate-800">
          开发环境自检
        </h1>
        <p class="mt-1.5 mb-0 text-sm text-slate-500">
          用于验证前端、后端与数据库三方连通性。本页仅作开发调试，不属于最终产品界面。
        </p>
      </div>
      <el-button type="primary" :loading="loading" @click="checkAll">
        重新检测
      </el-button>
    </div>

    <!-- 异常提示 -->
    <el-alert
      v-if="errorMessage"
      type="error"
      show-icon
      :closable="false"
      :title="`后端连接失败：${errorMessage}`"
    >
      <template #default>
        <p class="m-0 text-sm">
          请确认后端已在
          <code class="rounded bg-slate-100 px-1">http://127.0.0.1:8000</code>
          启动，且 Vite 代理配置生效。
        </p>
      </template>
    </el-alert>

    <!-- 三项核心状态 -->
    <div class="grid gap-4 md:grid-cols-3">
      <StatusCard
        label="前端运行状态"
        value="已加载"
        type="success"
        hint="Vue 3 + Vite 开发服务器渲染正常"
      />
      <StatusCard
        label="后端连接状态"
        :value="backendOnline ? '已连接' : '未连接'"
        :type="backendOnline ? 'success' : 'danger'"
        :hint="
          backendOnline
            ? 'FastAPI /api/v1/health 响应正常'
            : '无法访问 /api/v1/health'
        "
      />
      <StatusCard
        label="当前项目名称"
        :value="project?.name ?? health?.project ?? '—'"
        :type="project ? 'success' : 'info'"
        :hint="project?.name_cn ? `中文名：${project.name_cn}` : '等待后端返回'"
      />
    </div>

    <!-- 详细信息 -->
    <el-card shadow="never" class="rounded-xl border-slate-200">
      <template #header>
        <div class="flex items-center justify-between">
          <span class="text-sm font-medium text-slate-700">环境详细信息</span>
          <span class="text-xs text-slate-400">
            {{ lastCheckedAt ? `最后检测：${lastCheckedAt}` : '尚未检测' }}
          </span>
        </div>
      </template>

      <el-descriptions :column="2" border size="default">
        <el-descriptions-item label="项目名称">
          {{ project?.name ?? '—' }}
        </el-descriptions-item>
        <el-descriptions-item label="中文名称">
          {{ project?.name_cn ?? '—' }}
        </el-descriptions-item>
        <el-descriptions-item label="系统版本">
          {{ project?.version ?? '—' }}
        </el-descriptions-item>
        <el-descriptions-item label="运行环境">
          <el-tag size="small" effect="light" type="info">
            {{ project?.environment ?? '—' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="接口前缀">
          {{ project?.api_prefix ?? '—' }}
        </el-descriptions-item>
        <el-descriptions-item label="数据库类型">
          {{ project?.database.dialect ?? '—' }}
        </el-descriptions-item>
        <el-descriptions-item label="数据库连接">
          <el-tag
            size="small"
            effect="light"
            :type="databaseConnected ? 'success' : 'danger'"
          >
            {{ databaseConnected ? '连接正常' : '连接失败' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="连接串">
          <code class="text-xs text-slate-500">
            {{ project?.database.url_masked ?? '—' }}
          </code>
        </el-descriptions-item>
      </el-descriptions>

      <p
        v-if="project?.database.error"
        class="mt-4 mb-0 rounded-lg bg-red-50 px-3 py-2 text-xs text-red-600"
      >
        数据库错误：{{ project.database.error }}
      </p>

      <div class="mt-4 flex flex-wrap items-center gap-3">
        <el-link
          type="primary"
          :underline="false"
          href="http://127.0.0.1:8000/docs"
          target="_blank"
        >
          打开后端 API 文档 →
        </el-link>
        <span class="text-xs text-slate-400">
          health 原始响应：
          <code class="text-slate-500">
            {{ health ? JSON.stringify(health) : '无' }}
          </code>
        </span>
      </div>
    </el-card>
  </div>
</template>
