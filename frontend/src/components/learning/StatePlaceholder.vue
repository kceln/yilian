<script setup lang="ts">
import { Loading, Search, Warning } from '@element-plus/icons-vue'

withDefaults(
  defineProps<{
    kind: 'loading' | 'empty' | 'error'
    title?: string
    description?: string
    retryText?: string
    /** loading 状态的骨架行数 */
    rows?: number
  }>(),
  {
    title: '',
    description: '',
    retryText: '重新加载',
    rows: 3,
  },
)

const emit = defineEmits<{ (e: 'retry'): void }>()
</script>

<template>
  <!-- 加载中：骨架屏，不留空白也不显示假内容 -->
  <div v-if="kind === 'loading'" class="flex flex-col gap-3" aria-busy="true">
    <div
      v-for="row in rows"
      :key="row"
      class="animate-pulse rounded-card border border-line bg-surface p-5"
    >
      <div class="h-4 w-2/5 rounded bg-brand-100" />
      <div class="mt-3 h-3 w-full rounded bg-brand-50" />
      <div class="mt-2 h-3 w-3/4 rounded bg-brand-50" />
      <div class="mt-4 flex gap-2">
        <div class="h-5 w-16 rounded-pill bg-brand-50" />
        <div class="h-5 w-14 rounded-pill bg-brand-50" />
        <div class="h-5 w-16 rounded-pill bg-brand-50" />
      </div>
    </div>
    <p class="m-0 text-center text-caption text-muted">正在加载内容…</p>
  </div>

  <!-- 空 / 错误 -->
  <div
    v-else
    class="flex flex-col items-center justify-center rounded-card border border-dashed border-line-strong bg-surface px-6 py-14 text-center"
  >
    <div
      class="grid h-14 w-14 place-items-center rounded-full"
      :class="kind === 'error' ? 'bg-danger-soft text-danger' : 'bg-brand-50 text-primary'"
    >
      <el-icon :size="26">
        <Warning v-if="kind === 'error'" />
        <Search v-else />
      </el-icon>
    </div>

    <p class="mt-4 mb-0 text-h3 font-semibold text-title">
      {{ title || (kind === 'error' ? '加载失败' : '暂无内容') }}
    </p>
    <p v-if="description" class="mt-1.5 mb-0 max-w-md text-body text-muted">
      {{ description }}
    </p>

    <div class="mt-5 flex flex-wrap items-center justify-center gap-2">
      <el-button v-if="kind === 'error'" type="primary" @click="emit('retry')">
        <el-icon class="mr-1"><Loading /></el-icon>
        {{ retryText }}
      </el-button>
      <slot name="actions" />
    </div>
  </div>
</template>
