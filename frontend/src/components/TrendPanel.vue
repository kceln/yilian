<script setup lang="ts">
import { computed } from 'vue'

import DashboardPanel from '@/components/DashboardPanel.vue'
import LearningTrendChart from '@/components/LearningTrendChart.vue'
import type { TrendPoint } from '@/types/dashboard'

const props = defineProps<{ data: TrendPoint[] }>()

const totalMinutes = computed(() =>
  props.data.reduce((sum, point) => sum + point.minutes, 0),
)

const averageMinutes = computed(() =>
  Math.round(totalMinutes.value / (props.data.length || 1)),
)
</script>

<template>
  <DashboardPanel
    title="学习趋势"
    desc="最近 7 天每天的学习时长，单位：分钟"
    demo
  >
    <template #action>
      <div class="text-right">
        <p class="m-0 text-[11px] leading-none text-muted">7 天累计</p>
        <p class="mt-1 mb-0 text-h2 leading-none font-semibold text-title">
          {{ totalMinutes }}
          <span class="text-caption font-normal text-muted">分钟</span>
        </p>
      </div>
    </template>

    <LearningTrendChart :data="data" />

    <p class="mt-2 mb-0 text-[11px] leading-none text-muted">
      日均 {{ averageMinutes }} 分钟
    </p>
  </DashboardPanel>
</template>
