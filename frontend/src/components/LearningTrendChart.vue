<script setup lang="ts">
import { LineChart } from 'echarts/charts'
import { GridComponent, TooltipComponent } from 'echarts/components'
import * as echarts from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'

import type { TrendPoint } from '@/types/dashboard'

// 按需注册，避免把整个 ECharts 打进产物
echarts.use([LineChart, GridComponent, TooltipComponent, CanvasRenderer])

const props = defineProps<{ data: TrendPoint[] }>()

type TooltipParam = { axisValue: string; data: number }

const chartEl = ref<HTMLDivElement | null>(null)
let chart: echarts.ECharts | null = null
let observer: ResizeObserver | null = null

function buildOption(data: TrendPoint[]): echarts.EChartsCoreOption {
  return {
    grid: { top: 18, right: 14, bottom: 4, left: 4, containLabel: true },
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#ffffff',
      borderColor: '#e6ede7',
      borderWidth: 1,
      padding: [8, 12],
      textStyle: { color: '#526258', fontSize: 12 },
      extraCssText:
        'box-shadow: 0 6px 18px rgba(36,53,43,0.08); border-radius: 10px;',
      formatter: (params: TooltipParam[]) => {
        const point = params[0]
        if (!point) return ''
        return `${point.axisValue}<br/>学习时长：${point.data} 分钟`
      },
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: data.map((item) => item.date),
      axisLine: { lineStyle: { color: '#e6ede7' } },
      axisTick: { show: false },
      axisLabel: { color: '#89968d', fontSize: 11, margin: 12 },
    },
    yAxis: {
      type: 'value',
      splitLine: { lineStyle: { color: '#eef3ef', type: 'dashed' } },
      axisLabel: { color: '#89968d', fontSize: 11 },
    },
    series: [
      {
        name: '学习时长',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 7,
        data: data.map((item) => item.minutes),
        lineStyle: { width: 2.4, color: '#5b9878' },
        itemStyle: { color: '#5b9878', borderColor: '#ffffff', borderWidth: 2 },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(91,152,120,0.20)' },
              { offset: 1, color: 'rgba(91,152,120,0.01)' },
            ],
          },
        },
      },
    ],
  }
}

function render(): void {
  chart?.setOption(buildOption(props.data), true)
}

onMounted(async () => {
  await nextTick()
  if (!chartEl.value) return

  chart = echarts.init(chartEl.value)
  render()

  // 容器宽度变化（含侧边栏折叠、窗口缩放）时同步图表尺寸
  observer = new ResizeObserver(() => chart?.resize())
  observer.observe(chartEl.value)
})

watch(() => props.data, render, { deep: true })

onBeforeUnmount(() => {
  observer?.disconnect()
  observer = null
  chart?.dispose()
  chart = null
})
</script>

<template>
  <div
    ref="chartEl"
    class="h-[220px] w-full sm:h-[260px]"
    role="img"
    aria-label="最近七天学习时长趋势图（演示数据）"
  />
</template>
