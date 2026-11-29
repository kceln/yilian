<script setup lang="ts">
import { BarChart, LineChart } from 'echarts/charts'
import {
  GridComponent,
  LegendComponent,
  TooltipComponent,
} from 'echarts/components'
import * as echarts from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { Flag } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'

import { reportApi } from '@/api/modules/report'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { ReportOut } from '@/types/report'

echarts.use([
  BarChart,
  LineChart,
  GridComponent,
  TooltipComponent,
  LegendComponent,
  CanvasRenderer,
])

const router = useRouter()

const ranges = [
  { key: 'today', label: '今日' },
  { key: '7d', label: '近 7 天' },
  { key: '30d', label: '近 30 天' },
  { key: 'all', label: '累计' },
]

const range = ref('all')
const report = ref<ReportOut | null>(null)
const loading = ref(true)
const errorMessage = ref('')

// 学习目标编辑
const goalDialogVisible = ref(false)
const goalSaving = ref(false)
const goalForm = ref({ daily_new_words: 0, daily_review_words: 0, daily_drill_questions: 0, daily_sentences: 0 })

const trendEl = ref<HTMLDivElement | null>(null)
const masteryEl = ref<HTMLDivElement | null>(null)
let trendChart: echarts.ECharts | null = null
let masteryChart: echarts.ECharts | null = null

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await reportApi.overview(range.value)
    report.value = response.data
    await nextTick()
    renderCharts()
  } catch (error) {
    report.value = null
    errorMessage.value = error instanceof Error ? error.message : '加载学习报告失败'
  } finally {
    loading.value = false
  }
}

function renderTrendChart(): void {
  if (!trendEl.value || !report.value) return
  const trend = report.value.daily_trend
  const hasData = trend.some((p) => p.recite + p.drill + p.sentence + p.practice > 0)
  trendChart = trendChart ?? echarts.init(trendEl.value)
  trendChart.setOption(
    {
      grid: { top: 40, right: 14, bottom: 4, left: 4, containLabel: true },
      legend: { top: 0, textStyle: { color: '#89968d', fontSize: 11 } },
      tooltip: { trigger: 'axis', backgroundColor: '#ffffff', borderColor: '#e6ede7', textStyle: { color: '#526258', fontSize: 12 } },
      xAxis: {
        type: 'category',
        data: trend.map((p) => p.date.slice(5)),
        axisLine: { lineStyle: { color: '#e6ede7' } },
        axisTick: { show: false },
        axisLabel: { color: '#89968d', fontSize: 10 },
      },
      yAxis: {
        type: 'value',
        minInterval: 1,
        splitLine: { lineStyle: { color: '#eef3ef', type: 'dashed' } },
        axisLabel: { color: '#89968d', fontSize: 11 },
      },
      series: [
        { name: '背诵', type: 'bar', stack: 'total', data: trend.map((p) => p.recite), itemStyle: { color: '#5b9878' } },
        { name: '专项', type: 'bar', stack: 'total', data: trend.map((p) => p.drill), itemStyle: { color: '#7db79a' } },
        { name: '句子', type: 'bar', stack: 'total', data: trend.map((p) => p.sentence), itemStyle: { color: '#a3c9b4' } },
        { name: '真题', type: 'bar', stack: 'total', data: trend.map((p) => p.practice), itemStyle: { color: '#c9dfd2' } },
      ],
    },
    true,
  )
  if (!hasData) {
    // 无数据时叠加空提示（不破坏坐标轴）
  }
}

function renderMasteryChart(): void {
  if (!masteryEl.value || !report.value) return
  const trend = report.value.mastery_trend
  masteryChart = masteryChart ?? echarts.init(masteryEl.value)
  masteryChart.setOption(
    {
      grid: { top: 20, right: 14, bottom: 4, left: 4, containLabel: true },
      tooltip: { trigger: 'axis', backgroundColor: '#ffffff', borderColor: '#e6ede7', textStyle: { color: '#526258', fontSize: 12 } },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: trend.map((p) => p.date.slice(5)),
        axisLine: { lineStyle: { color: '#e6ede7' } },
        axisTick: { show: false },
        axisLabel: { color: '#89968d', fontSize: 10 },
      },
      yAxis: {
        type: 'value',
        minInterval: 1,
        splitLine: { lineStyle: { color: '#eef3ef', type: 'dashed' } },
        axisLabel: { color: '#89968d', fontSize: 11 },
      },
      series: [
        {
          name: '已掌握',
          type: 'line',
          smooth: true,
          symbol: 'none',
          data: trend.map((p) => p.mastered),
          lineStyle: { width: 2.4, color: '#5b9878' },
          itemStyle: { color: '#5b9878' },
          areaStyle: {
            color: {
              type: 'linear',
              x: 0, y: 0, x2: 0, y2: 1,
              colorStops: [
                { offset: 0, color: 'rgba(91,152,120,0.20)' },
                { offset: 1, color: 'rgba(91,152,120,0.01)' },
              ],
            },
          },
        },
      ],
    },
    true,
  )
}

function renderCharts(): void {
  renderTrendChart()
  renderMasteryChart()
}

function changeRange(key: string): void {
  if (range.value === key) return
  range.value = key
  load()
}

const hasAnyLearning = computed(() => {
  if (!report.value) return false
  const c = report.value.counts
  return (
    c.learned_words > 0 ||
    c.sentence_total > 0 ||
    c.practice_total > 0 ||
    c.drill_answers_total > 0
  )
})

const masteredPercent = computed(() => {
  if (!report.value) return 0
  const c = report.value.counts
  if (c.learned_words === 0) return 0
  return Math.round((c.mastered_words / c.learned_words) * 100)
})

function openGoalDialog(): void {
  if (!report.value) return
  const g = report.value.goals
  goalForm.value = {
    daily_new_words: g.daily_new_words ?? 0,
    daily_review_words: g.daily_review_words ?? 0,
    daily_drill_questions: g.daily_drill_questions ?? 0,
    daily_sentences: g.daily_sentences ?? 0,
  }
  goalDialogVisible.value = true
}

async function saveGoals(): Promise<void> {
  goalSaving.value = true
  try {
    const response = await reportApi.updateGoals(goalForm.value)
    if (report.value) {
      report.value.goals = response.data as unknown as Record<string, number>
    }
    ElMessage.success('学习目标已保存')
    goalDialogVisible.value = false
    load()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '保存失败')
  } finally {
    goalSaving.value = false
  }
}

onMounted(() => {
  load()
})

watch(
  () => report.value,
  () => {
    nextTick(() => renderCharts())
  },
  { deep: true },
)

onBeforeUnmount(() => {
  trendChart?.dispose()
  masteryChart?.dispose()
  trendChart = null
  masteryChart = null
})
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <header class="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
      <div class="min-w-0">
        <h1 class="m-0 text-h1 font-semibold text-title">学习报告</h1>
        <p class="mt-1.5 mb-0 text-[13px] text-muted">
          汇总词汇、专项练习、句子翻译与真题练习的真实学习记录。
        </p>
      </div>
      <el-button @click="openGoalDialog">
        <el-icon class="mr-1"><Flag /></el-icon>
        学习目标
      </el-button>
    </header>

    <!-- 范围切换 -->
    <div class="flex flex-wrap gap-2">
      <el-button
        v-for="r in ranges"
        :key="r.key"
        :type="range === r.key ? 'primary' : 'default'"
        size="small"
        @click="changeRange(r.key)"
      >
        {{ r.label }}
      </el-button>
    </div>

    <StatePlaceholder v-if="loading" kind="loading" :rows="3" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="学习报告加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <template v-else-if="report">
      <!-- 空状态：从未学习 -->
      <StatePlaceholder
        v-if="!hasAnyLearning"
        kind="empty"
        title="还没有学习记录"
        description="开始背诵单词或做专项练习后，这里会生成你的专属学习报告。"
      >
        <template #actions>
          <el-button type="primary" @click="router.push('/recite')">开始背诵</el-button>
          <el-button @click="router.push('/drill')">专项练习</el-button>
        </template>
      </StatePlaceholder>

      <template v-else>
        <!-- 核心计数 -->
        <section class="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
          <div class="rounded-card border border-line bg-surface p-4 shadow-card">
            <p class="m-0 text-[1.5rem] font-semibold leading-tight text-primary">{{ report.counts.learned_words }}</p>
            <p class="mt-1 mb-0 text-caption text-muted">累计学习词条</p>
          </div>
          <div class="rounded-card border border-line bg-surface p-4 shadow-card">
            <p class="m-0 text-[1.5rem] font-semibold leading-tight text-primary">{{ report.counts.mastered_words }}</p>
            <p class="mt-1 mb-0 text-caption text-muted">已掌握词条</p>
          </div>
          <div class="rounded-card border border-line bg-surface p-4 shadow-card">
            <p class="m-0 text-[1.5rem] font-semibold leading-tight text-primary">{{ report.counts.familiar_words }}</p>
            <p class="mt-1 mb-0 text-caption text-muted">基本掌握</p>
          </div>
          <div class="rounded-card border border-line bg-surface p-4 shadow-card">
            <p class="m-0 text-[1.5rem] font-semibold leading-tight text-primary">{{ report.counts.review_due }}</p>
            <p class="mt-1 mb-0 text-caption text-muted">待复习</p>
          </div>
          <div class="rounded-card border border-line bg-surface p-4 shadow-card">
            <p class="m-0 text-[1.5rem] font-semibold leading-tight text-primary">{{ report.counts.wrong_words }}</p>
            <p class="mt-1 mb-0 text-caption text-muted">错词数量</p>
          </div>
          <div class="rounded-card border border-line bg-surface p-4 shadow-card">
            <p class="m-0 text-[1.5rem] font-semibold leading-tight text-primary">{{ report.counts.drill_answers_total }}</p>
            <p class="mt-1 mb-0 text-caption text-muted">专项练习答题数</p>
          </div>
          <div class="rounded-card border border-line bg-surface p-4 shadow-card">
            <p class="m-0 text-[1.5rem] font-semibold leading-tight text-primary">
              {{ report.counts.drill_accuracy === null ? '—' : report.counts.drill_accuracy + '%' }}
            </p>
            <p class="mt-1 mb-0 text-caption text-muted">专项练习正确率</p>
          </div>
          <div class="rounded-card border border-line bg-surface p-4 shadow-card">
            <p class="m-0 text-[1.5rem] font-semibold leading-tight text-primary">{{ report.counts.sentence_total }}</p>
            <p class="mt-1 mb-0 text-caption text-muted">累计句子翻译</p>
          </div>
          <div class="rounded-card border border-line bg-surface p-4 shadow-card">
            <p class="m-0 text-[1.5rem] font-semibold leading-tight text-primary">{{ report.counts.practice_total }}</p>
            <p class="mt-1 mb-0 text-caption text-muted">累计真题练习</p>
          </div>
        </section>

        <!-- 掌握进度条 -->
        <section class="rounded-card border border-line bg-surface p-5 shadow-card">
          <h2 class="m-0 text-h3 font-semibold text-title">词汇掌握进度</h2>
          <div class="mt-3 flex items-center gap-3">
            <div class="h-2.5 flex-1 overflow-hidden rounded-full bg-brand-50">
              <div
                class="h-full rounded-full bg-primary transition-all"
                :style="{ width: masteredPercent + '%' }"
              />
            </div>
            <span class="shrink-0 text-body font-medium text-title">{{ masteredPercent }}%</span>
          </div>
          <p class="mt-2 mb-0 text-caption text-muted">
            已掌握 {{ report.counts.mastered_words }} / 已学习 {{ report.counts.learned_words }} 个词条。
          </p>
        </section>

        <!-- 今日建议任务 -->
        <section
          v-if="report.tasks.length > 0"
          class="rounded-card border border-line bg-surface p-5 shadow-card"
        >
          <div class="flex items-center justify-between">
            <h2 class="m-0 text-h3 font-semibold text-title">今日建议任务</h2>
            <span class="text-caption text-muted">按需完成，不强制</span>
          </div>
          <div class="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div
              v-for="task in report.tasks"
              :key="task.kind"
              class="flex items-center justify-between gap-3 rounded-control bg-brand-50 p-3"
            >
              <div class="min-w-0">
                <p class="m-0 text-body font-medium text-title">{{ task.title }}</p>
                <p class="mt-0.5 mb-0 text-caption text-muted">{{ task.description }}</p>
              </div>
              <el-button size="small" type="primary" plain @click="router.push(task.route)">
                去练习
              </el-button>
            </div>
          </div>
        </section>

        <!-- 主题分析 -->
        <section class="rounded-card border border-line bg-surface p-5 shadow-card">
          <h2 class="m-0 text-h3 font-semibold text-title">十大主题学习情况</h2>
          <p class="mt-1 mb-0 text-caption text-muted">已掌握 / 基本掌握 / 待复习 / 薄弱（基于复习算法与真实记录）</p>
          <div class="mt-4 overflow-x-auto">
            <table class="w-full min-w-[640px] border-collapse text-body">
              <thead>
                <tr class="text-left text-caption text-muted">
                  <th class="py-2 pr-3 font-medium">主题</th>
                  <th class="py-2 pr-3 text-right font-medium">已学</th>
                  <th class="py-2 pr-3 text-right font-medium">已掌握</th>
                  <th class="py-2 pr-3 text-right font-medium">基本掌握</th>
                  <th class="py-2 pr-3 text-right font-medium">待复习</th>
                  <th class="py-2 pr-3 text-right font-medium">薄弱</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="t in report.topics"
                  :key="t.topic"
                  class="border-t border-line"
                  :class="t.is_weak_topic ? 'bg-warning-soft' : ''"
                >
                  <td class="py-2 pr-3">
                    <span class="font-medium text-title">{{ t.label }}</span>
                    <span
                      v-if="t.is_weak_topic"
                      class="ml-2 rounded-pill bg-warning px-1.5 py-0.5 text-[10px] text-white"
                    >薄弱主题</span>
                  </td>
                  <td class="py-2 pr-3 text-right">{{ t.learned }}</td>
                  <td class="py-2 pr-3 text-right text-primary">{{ t.mastered }}</td>
                  <td class="py-2 pr-3 text-right">{{ t.familiar }}</td>
                  <td class="py-2 pr-3 text-right">{{ t.review_due }}</td>
                  <td class="py-2 pr-3 text-right">{{ t.weak }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <!-- 学习趋势 -->
        <section class="rounded-card border border-line bg-surface p-5 shadow-card">
          <h2 class="m-0 text-h3 font-semibold text-title">每日学习量</h2>
          <div v-if="report.daily_trend.some((p) => p.recite + p.drill + p.sentence + p.practice > 0)" class="mt-3">
            <div ref="trendEl" class="h-[240px] w-full" role="img" aria-label="每日学习量堆叠柱状图" />
          </div>
          <StatePlaceholder v-else kind="empty" title="暂无学习量数据" :description="''" />
        </section>

        <section class="rounded-card border border-line bg-surface p-5 shadow-card">
          <h2 class="m-0 text-h3 font-semibold text-title">词汇掌握数量变化</h2>
          <div v-if="report.mastery_trend.some((p) => p.mastered > 0)" class="mt-3">
            <div ref="masteryEl" class="h-[240px] w-full" role="img" aria-label="词汇掌握数量变化折线图" />
          </div>
          <StatePlaceholder v-else kind="empty" title="暂无掌握数据" :description="''" />
        </section>

        <!-- 近期错词 & 长期未复习 -->
        <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <section class="rounded-card border border-line bg-surface p-5 shadow-card">
            <h2 class="m-0 text-h3 font-semibold text-title">近期错误较多</h2>
            <ul v-if="report.recent_wrong_items.length" class="m-0 mt-3 list-none p-0">
              <li
                v-for="w in report.recent_wrong_items"
                :key="w.item_id"
                class="flex items-center justify-between border-t border-line py-2 first:border-t-0"
              >
                <span class="font-medium text-title">{{ w.display_text }}</span>
                <span class="rounded-pill bg-danger-soft px-2 py-0.5 text-[11px] text-danger">
                  错 {{ w.wrong_times }} 次
                </span>
              </li>
            </ul>
            <p v-else class="mt-2 mb-0 text-caption text-muted">近 30 天没有答错的词。</p>
          </section>

          <section class="rounded-card border border-line bg-surface p-5 shadow-card">
            <h2 class="m-0 text-h3 font-semibold text-title">长期未复习</h2>
            <ul v-if="report.stale_items.length" class="m-0 mt-3 list-none p-0">
              <li
                v-for="s in report.stale_items"
                :key="s.item_id"
                class="flex items-center justify-between border-t border-line py-2 first:border-t-0"
              >
                <span class="font-medium text-title">{{ s.display_text }}</span>
                <span class="text-caption text-muted">{{ s.days_since }} 天未复习</span>
              </li>
            </ul>
            <p v-else class="mt-2 mb-0 text-caption text-muted">没有超过 15 天未复习的词。</p>
          </section>
        </div>

        <!-- 学习目标对照 -->
        <section class="rounded-card border border-line bg-surface p-5 shadow-card">
          <div class="flex items-center justify-between">
            <h2 class="m-0 text-h3 font-semibold text-title">今日目标对照</h2>
            <el-button text type="primary" @click="openGoalDialog">修改目标</el-button>
          </div>
          <div class="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-4">
            <div class="rounded-control bg-brand-50 p-3">
              <p class="m-0 text-body font-medium text-title">
                背诵 {{ report.goal_progress.new_words_done }}/{{ report.goals.daily_new_words }}
              </p>
              <p class="mt-0.5 mb-0 text-caption text-muted">每日背诵单词</p>
            </div>
            <div class="rounded-control bg-brand-50 p-3">
              <p class="m-0 text-body font-medium text-title">
                复习 {{ report.goal_progress.review_done }}/{{ report.goals.daily_review_words }}
              </p>
              <p class="mt-0.5 mb-0 text-caption text-muted">每日复习单词</p>
            </div>
            <div class="rounded-control bg-brand-50 p-3">
              <p class="m-0 text-body font-medium text-title">
                练习 {{ report.goal_progress.drill_done }}/{{ report.goals.daily_drill_questions }}
              </p>
              <p class="mt-0.5 mb-0 text-caption text-muted">每日练习题</p>
            </div>
            <div class="rounded-control bg-brand-50 p-3">
              <p class="m-0 text-body font-medium text-title">
                句子 {{ report.goal_progress.sentence_done }}/{{ report.goals.daily_sentences }}
              </p>
              <p class="mt-0.5 mb-0 text-caption text-muted">每日句子翻译</p>
            </div>
          </div>
        </section>
      </template>
    </template>

    <!-- 学习目标弹窗 -->
    <el-dialog v-model="goalDialogVisible" title="学习目标设置" width="420px">
      <el-form label-position="top">
        <el-form-item label="每日计划背诵单词数">
          <el-input-number v-model="goalForm.daily_new_words" :min="0" :max="500" class="w-full" />
        </el-form-item>
        <el-form-item label="每日计划复习单词数">
          <el-input-number v-model="goalForm.daily_review_words" :min="0" :max="1000" class="w-full" />
        </el-form-item>
        <el-form-item label="每日计划练习题数">
          <el-input-number v-model="goalForm.daily_drill_questions" :min="0" :max="500" class="w-full" />
        </el-form-item>
        <el-form-item label="每日计划句子翻译数">
          <el-input-number v-model="goalForm.daily_sentences" :min="0" :max="500" class="w-full" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="goalDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="goalSaving" @click="saveGoals">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>
