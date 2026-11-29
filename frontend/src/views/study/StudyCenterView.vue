<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { sentenceApi } from '@/api/modules/sentence'
import { practiceSessionApi } from '@/api/modules/practiceSession'
import { reportApi } from '@/api/modules/report'
import { studyApi } from '@/api/modules/study'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { SentenceStatsOut } from '@/types/sentence'
import type { PracticeStatsOut } from '@/types/practiceSession'
import type { ReportOut } from '@/types/report'
import type { StudyOverview } from '@/types/study'

const router = useRouter()

const overview = ref<StudyOverview | null>(null)
const sentenceStats = ref<SentenceStatsOut | null>(null)
const practiceStats = ref<PracticeStatsOut | null>(null)
const report = ref<ReportOut | null>(null)
const loading = ref(true)
const errorMessage = ref('')

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const [overviewResponse, sentenceResponse, practiceResponse, reportResponse] =
      await Promise.all([
        studyApi.overview(),
        sentenceApi.stats(),
        practiceSessionApi.stats(),
        reportApi.overview('today'),
      ])
    overview.value = overviewResponse.data
    sentenceStats.value = sentenceResponse.data
    practiceStats.value = practiceResponse.data
    report.value = reportResponse.data
  } catch (error) {
    overview.value = null
    sentenceStats.value = null
    practiceStats.value = null
    report.value = null
    errorMessage.value = error instanceof Error ? error.message : '加载学习概况失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)

const stats = [
  { key: 'word', label: '单词数量', value: () => overview.value?.counts.word_count ?? 0 },
  { key: 'phrase', label: '词组数量', value: () => overview.value?.counts.phrase_count ?? 0 },
  { key: 'new', label: '今日待学习', value: () => overview.value?.counts.new_due_today ?? 0 },
  { key: 'review', label: '今日待复习', value: () => overview.value?.counts.review_due_today ?? 0 },
  { key: 'mastered', label: '已掌握', value: () => overview.value?.counts.mastered_count ?? 0 },
  { key: 'wrong', label: '今日错词', value: () => overview.value?.counts.wrong_today ?? 0 },
  { key: 'weak', label: '薄弱词汇', value: () => overview.value?.counts.weakness_count ?? 0 },
  { key: 'strengthen', label: '建议强化', value: () => overview.value?.counts.recommend_strengthen ?? 0 },
]
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <header class="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
      <div class="min-w-0">
        <h1 class="m-0 text-h1 font-semibold text-title">词汇学习中心</h1>
        <p class="mt-1.5 mb-0 text-[13px] text-muted">
          浏览词汇、开始背诵，系统会根据你的反馈自动安排复习时间。
        </p>
      </div>
      <div class="flex flex-wrap items-center gap-2">
        <el-button type="primary" @click="router.push('/recite')">
          <el-icon class="mr-1"><Reading /></el-icon>
          开始背诵
        </el-button>
        <el-button @click="router.push('/report')">学习报告</el-button>
        <el-button @click="router.push('/wrongbook')">错题强化</el-button>
        <el-button @click="router.push('/weakness')">薄弱练习</el-button>
        <el-button @click="router.push('/sentence')">句子翻译</el-button>
      </div>
    </header>

    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="学习概况加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <template v-else-if="overview">
      <!-- 八个数字 -->
      <section class="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div
          v-for="stat in stats"
          :key="stat.key"
          class="rounded-card border border-line bg-surface p-4 shadow-card"
        >
          <p class="m-0 text-[1.75rem] font-semibold leading-tight text-primary">
            {{ stat.value() }}
          </p>
          <p class="mt-1 mb-0 text-caption text-muted">{{ stat.label }}</p>
        </div>
      </section>

      <!-- 快捷入口 -->
      <section class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
        <button
          v-for="entry in [
            { label: '浏览词汇', desc: '搜索与筛选重点词汇', to: '/vocabulary' },
            { label: '待复习', desc: '到期待复习的词', to: '/review' },
            { label: '错词强化', desc: '答错的词集中复习', to: '/wrongbook' },
            { label: '薄弱词汇', desc: '按薄弱程度专项提升', to: '/weakness' },
            { label: '已掌握', desc: '已经掌握的词', to: '/mastered' },
            { label: '专项练习', desc: '选择题自动判分', to: '/drill' },
            { label: '句子翻译', desc: '逐句翻译并自评', to: '/sentence' },
            { label: '真题专项', desc: '历年真题整套练习', to: '/practice-sessions' },
          ]"
          :key="entry.label"
          class="group flex flex-col items-start gap-1 rounded-card border border-line bg-surface p-4 text-left shadow-card transition-shadow hover:shadow-card-hover"
          @click="router.push(entry.to)"
        >
          <span class="text-h3 font-medium text-title">{{ entry.label }}</span>
          <span class="text-caption text-muted">{{ entry.desc }}</span>
        </button>
      </section>

      <!-- 今日任务与薄弱主题摘要 -->
      <section
        v-if="report && (report.tasks.length > 0 || report.weak_topics.length > 0)"
        class="flex flex-col gap-3 rounded-card border border-line bg-surface p-5 shadow-card"
      >
        <div class="flex items-center justify-between">
          <h2 class="m-0 text-h3 font-semibold text-title">今日学习建议</h2>
          <el-button text type="primary" @click="router.push('/report')">
            查看完整报告
          </el-button>
        </div>

        <div v-if="report.tasks.length" class="grid grid-cols-1 gap-2 sm:grid-cols-2">
          <div
            v-for="task in report.tasks.slice(0, 4)"
            :key="task.kind"
            class="flex items-center justify-between gap-2 rounded-control bg-brand-50 px-3 py-2"
          >
            <div class="min-w-0">
              <p class="m-0 text-body font-medium text-title">{{ task.title }}</p>
              <p class="mt-0.5 mb-0 truncate text-caption text-muted">{{ task.description }}</p>
            </div>
            <el-button size="small" type="primary" plain @click="router.push(task.route)">
              开始
            </el-button>
          </div>
        </div>

        <div v-if="report.weak_topics.length" class="flex flex-wrap items-center gap-2">
          <span class="text-caption text-muted">薄弱主题：</span>
          <span
            v-for="t in report.weak_topics"
            :key="t.topic"
            class="rounded-pill bg-warning-soft px-2 py-0.5 text-[11px] text-warning"
          >
            {{ t.label }}
          </span>
        </div>
      </section>

      <!-- 句子练习统计 -->
      <section
        v-if="sentenceStats"
        class="flex flex-col gap-3 rounded-card border border-line bg-surface p-5 shadow-card"
      >
        <div class="flex items-center justify-between">
          <h2 class="m-0 text-h3 font-semibold text-title">句子翻译练习</h2>
          <el-button text type="primary" @click="router.push('/sentence/history')">
            查看历史
          </el-button>
        </div>
        <div class="grid grid-cols-2 gap-3 sm:grid-cols-3">
          <div class="rounded-control bg-brand-50 p-3">
            <p class="m-0 text-[1.5rem] font-semibold text-primary">
              {{ sentenceStats.total_submitted }}
            </p>
            <p class="mt-0.5 mb-0 text-caption text-muted">累计完成句子</p>
          </div>
          <div class="rounded-control bg-brand-50 p-3">
            <p class="m-0 text-[1.5rem] font-semibold text-primary">
              {{ sentenceStats.today_submitted }}
            </p>
            <p class="mt-0.5 mb-0 text-caption text-muted">今日完成句子</p>
          </div>
          <div class="rounded-control bg-brand-50 p-3">
            <p class="m-0 text-[1.5rem] font-semibold text-primary">
              {{ sentenceStats.need_review }}
            </p>
            <p class="mt-0.5 mb-0 text-caption text-muted">需要复习的句子</p>
          </div>
        </div>
      </section>

      <!-- 真题专项练习统计 -->
      <section
        v-if="practiceStats"
        class="flex flex-col gap-3 rounded-card border border-line bg-surface p-5 shadow-card"
      >
        <div class="flex items-center justify-between">
          <h2 class="m-0 text-h3 font-semibold text-title">真题专项练习</h2>
          <el-button text type="primary" @click="router.push('/practice-sessions/history')">
            查看历史
          </el-button>
        </div>
        <div class="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
          <div class="rounded-control bg-brand-50 p-3">
            <p class="m-0 text-[1.5rem] font-semibold text-primary">
              {{ practiceStats.total_submitted }}
            </p>
            <p class="mt-0.5 mb-0 text-caption text-muted">累计练习题数</p>
          </div>
          <div class="rounded-control bg-brand-50 p-3">
            <p class="m-0 text-[1.5rem] font-semibold text-primary">
              {{ practiceStats.today_submitted }}
            </p>
            <p class="mt-0.5 mb-0 text-caption text-muted">今日练习题数</p>
          </div>
          <div class="rounded-control bg-brand-50 p-3">
            <p class="m-0 text-[1.5rem] font-semibold text-primary">
              {{ practiceStats.cet4_submitted }}
            </p>
            <p class="mt-0.5 mb-0 text-caption text-muted">四级练习</p>
          </div>
          <div class="rounded-control bg-brand-50 p-3">
            <p class="m-0 text-[1.5rem] font-semibold text-primary">
              {{ practiceStats.cet6_submitted }}
            </p>
            <p class="mt-0.5 mb-0 text-caption text-muted">六级练习</p>
          </div>
          <div class="rounded-control bg-brand-50 p-3">
            <p class="m-0 text-[1.5rem] font-semibold text-primary">
              {{ practiceStats.completed_sessions }}
            </p>
            <p class="mt-0.5 mb-0 text-caption text-muted">已完成练习次数</p>
          </div>
          <div class="rounded-control bg-brand-50 p-3">
            <p class="m-0 text-[1.5rem] font-semibold text-primary">
              {{ practiceStats.unpublished_past_exam }}
            </p>
            <p class="mt-0.5 mb-0 text-caption text-muted">已核验未练真题</p>
          </div>
        </div>
      </section>

      <p class="m-0 text-caption text-muted">
        说明：学习进度保存在本机浏览器（匿名标识），换设备或清除浏览器数据后不会保留。
      </p>
    </template>
  </div>
</template>
