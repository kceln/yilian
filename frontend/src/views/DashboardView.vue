<script setup lang="ts">
import { Collection, EditPen, Timer, TrendCharts } from '@element-plus/icons-vue'
import type { Component } from 'vue'

import ContinueLearningPanel from '@/components/ContinueLearningPanel.vue'
import DashboardStatCard from '@/components/DashboardStatCard.vue'
import QuickActionsPanel from '@/components/QuickActionsPanel.vue'
import TodayPlanPanel from '@/components/TodayPlanPanel.vue'
import TopicMasteryPanel from '@/components/TopicMasteryPanel.vue'
import TrendPanel from '@/components/TrendPanel.vue'
import WelcomePanel from '@/components/WelcomePanel.vue'
import {
  continueLearning,
  learningTrend,
  quickActions,
  statsOverview,
  todayPlan,
  topicMastery,
} from '@/mocks/dashboard'

/** 演示数据中的图标标识 → 实际图标组件 */
const iconMap: Record<string, Component> = {
  timer: Timer,
  edit: EditPen,
  collection: Collection,
  trend: TrendCharts,
}
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <!-- 模块一：欢迎区域 -->
    <WelcomePanel />

    <!-- 模块二：学习数据概览 -->
    <section
      class="grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-4"
      aria-label="学习数据概览"
    >
      <DashboardStatCard
        v-for="stat in statsOverview"
        :key="stat.key"
        :label="stat.label"
        :value="stat.value"
        :unit="stat.unit"
        :hint="stat.hint"
        :tone="stat.tone"
        :icon="iconMap[stat.icon] ?? Timer"
      />
    </section>

    <!-- 模块三 + 模块四：今日计划 / 继续学习 -->
    <section class="grid gap-4 sm:gap-5 lg:grid-cols-2 xl:grid-cols-3">
      <div class="xl:col-span-2">
        <TodayPlanPanel :plan="todayPlan" />
      </div>
      <div>
        <ContinueLearningPanel :item="continueLearning" />
      </div>
    </section>

    <!-- 模块五 + 模块六：学习趋势 / 薄弱主题 -->
    <section class="grid gap-4 sm:gap-5 lg:grid-cols-2 xl:grid-cols-3">
      <div class="xl:col-span-2">
        <TrendPanel :data="learningTrend" />
      </div>
      <div>
        <TopicMasteryPanel :topics="topicMastery" />
      </div>
    </section>

    <!-- 模块七：快捷入口 -->
    <QuickActionsPanel :actions="quickActions" />
  </div>
</template>
