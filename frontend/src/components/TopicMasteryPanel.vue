<script setup lang="ts">
import DashboardPanel from '@/components/DashboardPanel.vue'
import type { Tone, TopicMasteryItem } from '@/types/dashboard'

defineProps<{ topics: TopicMasteryItem[] }>()

const barClassMap: Record<Tone, string> = {
  primary: 'bg-primary',
  info: 'bg-info',
  warning: 'bg-warning',
  success: 'bg-success',
  danger: 'bg-danger',
}

const textClassMap: Record<Tone, string> = {
  primary: 'text-primary',
  info: 'text-info',
  warning: 'text-warning',
  success: 'text-success',
  danger: 'text-danger',
}
</script>

<template>
  <DashboardPanel title="薄弱主题" desc="按翻译主题统计的掌握程度" demo>
    <div class="flex flex-col gap-4">
      <div v-for="topic in topics" :key="topic.name">
        <div class="flex items-baseline justify-between gap-2">
          <span class="truncate text-body font-medium text-title">
            {{ topic.name }}
          </span>
          <span
            class="shrink-0 text-caption font-medium"
            :class="textClassMap[topic.tone]"
          >
            {{ topic.percent }}%
          </span>
        </div>

        <div class="mt-1.5 h-1.5 w-full overflow-hidden rounded-pill bg-brand-50">
          <div
            class="h-full rounded-pill transition-all duration-300"
            :class="barClassMap[topic.tone]"
            :style="{ width: `${topic.percent}%` }"
          />
        </div>
      </div>
    </div>

    <p class="mt-4 mb-0 text-[11px] leading-relaxed text-muted">
      掌握度越低越需要优先投入，建议从「科技创新」开始补。
    </p>
  </DashboardPanel>
</template>
