<script setup lang="ts">
import { ArrowRight, Document, EditPen, Lock, MagicStick, TrendCharts } from '@element-plus/icons-vue'
import { computed, onMounted, ref } from 'vue'

import { practiceApi } from '@/api/modules/practice'
import QuestionCard from '@/components/practice/QuestionCard.vue'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { PracticeOverview } from '@/types/practice'
import { formatDateTime } from '@/utils/datetime'

const overview = ref<PracticeOverview | null>(null)
const loading = ref(true)
const errorMessage = ref('')

const counts = computed(() => overview.value?.counts)
const drafts = computed(() =>
  counts.value ? Math.max(counts.value.attempts_total - counts.value.attempts_submitted, 0) : 0,
)

/** 三个入口都是真实筛选条件，点进去看到什么就是库里有什么 */
const entries = computed(() => {
  const base = { examType: '', sourceType: 'past_exam' }
  return [
    {
      key: 'cet4',
      title: '四级真题',
      description: '已核验出处的历年四级翻译题',
      count: counts.value?.past_exam_cet4 ?? 0,
      icon: Document,
      query: { ...base, examType: 'cet4' },
      accent: 'bg-info-soft text-info',
    },
    {
      key: 'cet6',
      title: '六级真题',
      description: '已核验出处的历年六级翻译题',
      count: counts.value?.past_exam_cet6 ?? 0,
      icon: TrendCharts,
      query: { ...base, examType: 'cet6' },
      accent: 'bg-warning-soft text-warning',
    },
    {
      key: 'mock',
      title: '原创模拟题',
      description: '平台按教材主题自撰，非真题',
      count: counts.value?.mock ?? 0,
      icon: MagicStick,
      query: { sourceType: 'mock' },
      accent: 'bg-primary-light text-primary',
    },
  ]
})

const stats = computed(() => [
  { label: '题库题目', value: counts.value?.total_questions ?? 0, hint: '全部可练习题目' },
  { label: '已完成练习', value: counts.value?.attempts_submitted ?? 0, hint: '已提交的记录' },
  { label: '未提交草稿', value: drafts.value, hint: '自动保存中' },
  { label: '我的练习次数', value: counts.value?.attempts_total ?? 0, hint: '含草稿与提交' },
])

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await practiceApi.overview()
    overview.value = response.data
  } catch (error) {
    overview.value = null
    errorMessage.value = error instanceof Error ? error.message : '加载题库数据失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <header class="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
      <div class="min-w-0">
        <h1 class="m-0 text-h1 font-semibold text-title">题库练习</h1>
        <p class="mt-1.5 mb-0 text-[13px] text-muted">
          按考试类型与来源选题，完成整段翻译并保存练习记录。
        </p>
      </div>
      <div class="flex shrink-0 items-center gap-2 self-start sm:self-auto">
        <!--
          私人材料入口刻意做得低调：它不是一个「功能亮点」，
          而是「这些材料不能公开、只能你自己用」的存放处。
          放得和三个题库入口一样醒目，会让人误以为它是平台正式内容。
        -->
        <RouterLink
          to="/practice/mine"
          class="inline-flex items-center gap-1.5 rounded-pill border border-line bg-surface px-3.5 py-1.5 text-caption font-medium text-muted no-underline transition-colors hover:border-line-strong hover:text-primary"
        >
          <el-icon :size="14"><Lock /></el-icon>
          我的材料
        </RouterLink>
        <RouterLink
          to="/practice/attempts"
          class="inline-flex items-center gap-1.5 rounded-pill border border-line bg-surface px-3.5 py-1.5 text-caption font-medium text-primary no-underline transition-colors hover:border-line-strong hover:bg-brand-50"
        >
          <el-icon :size="14"><EditPen /></el-icon>
          我的练习记录
          <el-icon :size="13"><ArrowRight /></el-icon>
        </RouterLink>
      </div>
    </header>

    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="题库数据加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <template v-else>
      <!-- 三个入口 -->
      <section class="grid gap-3 sm:grid-cols-2 xl:grid-cols-3" aria-label="题库入口">
        <RouterLink
          v-for="entry in entries"
          :key="entry.key"
          :to="{ path: '/practice/questions', query: entry.query }"
          class="group flex flex-col rounded-card border border-line bg-surface p-4 no-underline shadow-card transition-all duration-200 hover:-translate-y-0.5 hover:border-line-strong hover:shadow-card-hover sm:p-5"
        >
          <div class="flex items-start justify-between gap-3">
            <div
              class="grid h-9 w-9 place-items-center rounded-[10px]"
              :class="entry.accent"
            >
              <el-icon :size="17"><component :is="entry.icon" /></el-icon>
            </div>
            <span class="text-h1 font-semibold leading-none text-title">
              {{ entry.count }}
            </span>
          </div>
          <p class="mt-3 mb-0 text-h3 font-semibold text-title">{{ entry.title }}</p>
          <p class="mt-1 mb-0 text-[12px] text-muted">{{ entry.description }}</p>
          <span
            class="mt-3 inline-flex items-center gap-1 text-caption font-medium text-primary"
          >
            进入题库
            <el-icon
              :size="13"
              class="transition-transform duration-200 group-hover:translate-x-0.5"
            >
              <ArrowRight />
            </el-icon>
          </span>
        </RouterLink>
      </section>

      <!-- 统计 -->
      <section class="grid grid-cols-2 gap-3 xl:grid-cols-4" aria-label="练习统计">
        <div
          v-for="item in stats"
          :key="item.label"
          class="rounded-card border border-line bg-surface p-4 shadow-card"
        >
          <p class="m-0 text-caption text-muted">{{ item.label }}</p>
          <p class="mt-1 mb-0 text-display font-semibold leading-tight text-title">
            {{ item.value }}
          </p>
          <p class="mt-0.5 mb-0 text-[11px] text-disabled">{{ item.hint }}</p>
        </div>
      </section>

      <!-- 最近练习 + 内容状态 -->
      <div class="grid items-start gap-4 xl:grid-cols-[minmax(0,1.35fr)_minmax(0,1fr)]">
        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-5"
          aria-label="最近练习"
        >
          <div class="flex items-center justify-between gap-2">
            <h2 class="m-0 text-h3 font-semibold text-title">最近练习</h2>
            <RouterLink
              v-if="(overview?.recent_attempts.length ?? 0) > 0"
              to="/practice/attempts"
              class="text-caption text-primary no-underline hover:underline"
            >
              查看全部
            </RouterLink>
          </div>

          <p
            v-if="(overview?.recent_attempts.length ?? 0) === 0"
            class="mt-3 mb-0 rounded-control border border-dashed border-line-strong bg-brand-50/60 px-3 py-4 text-[12px] text-muted"
          >
            还没有练习记录。从下面的推荐题目开始，输入译文后会自动保存草稿。
          </p>

          <ul v-else class="m-0 mt-3 flex list-none flex-col gap-2 p-0">
            <li v-for="item in overview?.recent_attempts ?? []" :key="item.id">
              <RouterLink
                :to="`/practice/attempts/${item.id}`"
                class="flex items-center justify-between gap-3 rounded-control border border-line px-3 py-2.5 no-underline transition-colors hover:border-line-strong hover:bg-brand-50/50"
              >
                <div class="min-w-0">
                  <p class="m-0 truncate text-[13px] font-medium text-title">
                    {{ item.question_title }}
                  </p>
                  <p class="m-0 mt-0.5 text-[11px] text-muted">
                    {{ item.exam_type_label }} · {{ item.source_type_label }} ·
                    {{ formatDateTime(item.submitted_at ?? item.updated_at) }}
                  </p>
                </div>
                <span
                  class="shrink-0 rounded-pill px-2 py-0.5 text-[11px]"
                  :class="
                    item.status === 'submitted'
                      ? 'bg-success-soft text-success'
                      : 'bg-warning-soft text-warning'
                  "
                >
                  {{ item.status_label }}
                </span>
              </RouterLink>
            </li>
          </ul>
        </section>

        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-5"
          aria-label="内容状态"
        >
          <h2 class="m-0 text-h3 font-semibold text-title">真题核验状态</h2>
          <p class="mt-1.5 mb-0 text-[12px] leading-relaxed text-muted">
            只有「出处已核验 + 原文已授权」的真题才会进入列表，其余记录不会公开。
          </p>

          <dl class="mt-3 grid grid-cols-3 gap-2 text-center">
            <div class="rounded-control bg-brand-50 px-2 py-2.5">
              <dt class="m-0 text-[11px] text-muted">已核验</dt>
              <dd class="m-0 text-h2 font-semibold text-title">
                {{ counts?.past_exam ?? 0 }}
              </dd>
            </div>
            <div class="rounded-control bg-warning-soft px-2 py-2.5">
              <dt class="m-0 text-[11px] text-warning">待核验</dt>
              <dd class="m-0 text-h2 font-semibold text-warning">
                {{ counts?.pending_verification ?? 0 }}
              </dd>
            </div>
            <div class="rounded-control bg-info-soft px-2 py-2.5">
              <dt class="m-0 text-[11px] text-info">仅内部使用</dt>
              <dd class="m-0 text-h2 font-semibold text-info">
                {{ counts?.internal_only ?? 0 }}
              </dd>
            </div>
          </dl>

          <p
            v-if="(counts?.past_exam ?? 0) === 0"
            class="mt-3 mb-0 rounded-control border border-line bg-brand-50/60 px-3 py-2.5 text-[12px] leading-relaxed text-body"
          >
            当前库里<b>没有已核验的历年真题</b>，因此四级 / 六级真题入口是空的。
            这是真实状态，不是加载失败。真题需要提供年份、批次与可核对的来源，
            经核验并确认授权后才会公开，平台不会用自编题目冒充真题。
          </p>
        </section>
      </div>

      <!-- 推荐练习 -->
      <section aria-label="推荐练习">
        <div class="mb-3 flex items-end justify-between gap-2">
          <h2 class="m-0 text-h3 font-semibold text-title">推荐练习</h2>
          <RouterLink
            to="/practice/questions"
            class="text-caption text-primary no-underline hover:underline"
          >
            浏览全部题目
          </RouterLink>
        </div>

        <p
          v-if="(overview?.recommended.length ?? 0) === 0"
          class="m-0 rounded-card border border-dashed border-line-strong bg-surface px-4 py-10 text-center text-[13px] text-muted"
        >
          题库暂时没有可练习的题目。
        </p>

        <div v-else class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <QuestionCard
            v-for="question in overview?.recommended ?? []"
            :key="question.id"
            :question="question"
          />
        </div>
      </section>

      <p class="m-0 text-[11px] leading-relaxed text-disabled">
        练习记录以本机浏览器的匿名标识保存，不做账号登录；更换浏览器、设备或清除缓存后，
        历史记录不会跟随。后续接入账号体系时会提供迁移方案。
      </p>
    </template>
  </div>
</template>
