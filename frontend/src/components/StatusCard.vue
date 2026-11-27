<script setup lang="ts">
import { computed } from 'vue'

type CardType = 'success' | 'danger' | 'warning' | 'info'

const props = withDefaults(
  defineProps<{
    label: string
    value: string
    type?: CardType
    hint?: string
  }>(),
  { type: 'info', hint: '' },
)

const typeText = computed(() => {
  const map: Record<CardType, string> = {
    success: '正常',
    danger: '异常',
    warning: '警告',
    info: '未知',
  }
  return map[props.type]
})

const dotClass = computed(() => {
  const map: Record<CardType, string> = {
    success: 'bg-emerald-500',
    danger: 'bg-red-500',
    warning: 'bg-amber-500',
    info: 'bg-slate-400',
  }
  return map[props.type]
})
</script>

<template>
  <div
    class="h-full rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition hover:shadow-md"
  >
    <div class="flex items-center justify-between">
      <span class="text-sm text-slate-500">{{ label }}</span>
      <span class="flex items-center gap-1.5 text-xs text-slate-400">
        <span class="h-1.5 w-1.5 rounded-full" :class="dotClass" />
        {{ typeText }}
      </span>
    </div>
    <div class="mt-3 text-xl font-semibold tracking-tight text-slate-800">
      {{ value }}
    </div>
    <p v-if="hint" class="mt-1.5 text-xs leading-relaxed text-slate-400">
      {{ hint }}
    </p>
  </div>
</template>
