<script setup lang="ts">
import { computed, type Component } from 'vue'

import type { Tone } from '@/types/dashboard'

const props = defineProps<{
  label: string
  value: string
  unit: string
  hint: string
  icon: Component
  tone: Tone
}>()

const iconClass = computed(() => {
  const map: Record<Tone, string> = {
    primary: 'bg-primary-light text-primary',
    info: 'bg-info-soft text-info',
    warning: 'bg-warning-soft text-warning',
    success: 'bg-success-soft text-success',
    danger: 'bg-danger-soft text-danger',
  }
  return map[props.tone]
})
</script>

<template>
  <div
    class="rounded-card border border-line bg-surface p-4 shadow-card transition-shadow duration-200 hover:shadow-card-hover sm:p-5"
  >
    <div
      class="grid h-10 w-10 place-items-center rounded-[12px]"
      :class="iconClass"
    >
      <el-icon :size="19"><component :is="icon" /></el-icon>
    </div>

    <p class="mt-3.5 mb-0 text-caption text-muted sm:mt-4">{{ label }}</p>

    <p class="mt-1 mb-0 flex items-baseline gap-1">
      <span class="text-[24px] font-semibold leading-none text-title sm:text-[26px]">
        {{ value }}
      </span>
      <span class="text-caption text-muted">{{ unit }}</span>
    </p>

    <p class="mt-2 mb-0 line-clamp-2 text-[11px] leading-relaxed text-muted">
      {{ hint }}
    </p>
  </div>
</template>
