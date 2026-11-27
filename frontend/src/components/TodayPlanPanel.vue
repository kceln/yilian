<script setup lang="ts">
import { CircleCheckFilled, Clock } from '@element-plus/icons-vue'
import { computed } from 'vue'

import DashboardPanel from '@/components/DashboardPanel.vue'
import type { TaskStatus, TodayPlanData } from '@/types/dashboard'

const props = defineProps<{ plan: TodayPlanData }>()

const total = computed(() => props.plan.tasks.length)
const doneCount = computed(
  () => props.plan.tasks.filter((task) => task.status === 'done').length,
)
const percent = computed(() =>
  total.value === 0 ? 0 : Math.round((doneCount.value / total.value) * 100),
)

const statusText: Record<TaskStatus, string> = {
  done: '已完成',
  doing: '进行中',
  todo: '待开始',
}

const statusClass: Record<TaskStatus, string> = {
  done: 'text-primary',
  doing: 'text-warning',
  todo: 'text-muted',
}
</script>

<template>
  <DashboardPanel
    title="今日学习计划"
    desc="按计划完成三件小事，比一次刷完更有效"
    demo
  >
    <!-- 总体进度 -->
    <div class="mb-4">
      <div class="flex items-center justify-between text-caption">
        <span class="text-muted">今日进度</span>
        <span class="font-medium text-title">
          {{ doneCount }}/{{ total }} 已完成
        </span>
      </div>
      <div class="mt-2 h-1.5 w-full overflow-hidden rounded-pill bg-brand-100">
        <div
          class="h-full rounded-pill bg-primary transition-all duration-300"
          :style="{ width: `${percent}%` }"
        />
      </div>
    </div>

    <!-- 任务列表 -->
    <ul class="m-0 flex list-none flex-col gap-2 p-0">
      <li
        v-for="task in plan.tasks"
        :key="task.id"
        class="flex items-start gap-3 rounded-control border border-line bg-surface px-3.5 py-3"
      >
        <el-icon
          :size="16"
          class="mt-0.5 shrink-0"
          :class="task.status === 'done' ? 'text-primary' : 'text-muted'"
        >
          <CircleCheckFilled v-if="task.status === 'done'" />
          <Clock v-else />
        </el-icon>

        <div class="min-w-0 flex-1">
          <p class="m-0 text-body leading-snug text-title">
            {{ task.title }}
          </p>
          <p class="mt-0.5 mb-0 text-[11px] leading-none text-muted">
            {{ task.duration }} 分钟 ·
            <span :class="statusClass[task.status]">
              {{ statusText[task.status] }}
            </span>
          </p>
        </div>
      </li>
    </ul>

    <p class="mt-3 mb-0 text-[11px] leading-relaxed text-muted">
      今日目标 {{ plan.targetMinutes }} 分钟，任务系统尚未开放，此处仅作界面演示。
    </p>
  </DashboardPanel>
</template>
