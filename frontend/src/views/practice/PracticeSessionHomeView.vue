<script setup lang="ts">
import { Document, MagicStick, TrendCharts, WarningFilled } from '@element-plus/icons-vue'
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { practiceApi } from '@/api/modules/practice'
import { practiceSessionApi } from '@/api/modules/practiceSession'
import type { PracticeTaxonomy } from '@/types/practice'

const router = useRouter()

const taxonomy = ref<PracticeTaxonomy>({
  exam_types: [],
  source_types: [],
  topics: [],
  difficulties: [],
  years: [],
})

const sourceType = ref<'past_exam' | 'mock'>('past_exam')
const examType = ref('')
const topic = ref('')
const mode = ref<'sequential' | 'random'>('sequential')
const count = ref(10)

const loading = ref(false)
const errorMessage = ref('')

/** 真题的年份 / 场次尚未核验，不提供年份筛选；模拟题天然无年份 */
const topics = computed(() => taxonomy.value.topics ?? [])

async function start(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await practiceSessionApi.start({
      source_type: sourceType.value,
      exam_type: examType.value || undefined,
      topic: topic.value || undefined,
      mode: mode.value,
      count: count.value,
    })
    const sessionId = response.data?.session_id
    if (sessionId) {
      void router.push({ path: '/practice-sessions/session', query: { id: String(sessionId) } })
    } else {
      errorMessage.value = '创建练习失败，请重试'
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '创建练习失败'
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  try {
    const response = await practiceApi.taxonomy()
    if (response.data) taxonomy.value = response.data
  } catch {
    // 字典失败不阻塞，主题筛选退化为空
  }
})
</script>

<template>
  <div class="mx-auto flex w-full max-w-2xl flex-col gap-4 sm:gap-5">
    <header>
      <h1 class="m-0 text-h1 font-semibold text-title">真题专项练习</h1>
      <p class="mt-1.5 mb-0 text-[13px] text-muted">
        按级别与来源组卷，整套连续完成整段翻译，逐题自评并复盘。
      </p>
    </header>

    <!-- 年份场次核验提示 -->
    <section
      class="flex items-start gap-2 rounded-control border border-warning/30 bg-warning-soft px-3 py-3 text-[13px] leading-relaxed text-body"
    >
      <el-icon class="mt-0.5 shrink-0 text-warning" :size="15"><WarningFilled /></el-icon>
      <div>
        <strong class="text-title">关于真题年份与场次</strong>
        <p class="mt-1 mb-0">
          当前真题的年份、月份、场次均为整理者标注，<b>未经官方核验</b>，可能与真实考试批次不符，
          请勿当作官方真题引用。因此这里不按年份筛选，仅提供「真题专项组合练习」；
          平台不虚构完整历年试卷。
        </p>
      </div>
    </section>

    <section class="flex flex-col gap-5 rounded-card border border-line bg-surface p-5 shadow-card sm:p-6">
      <!-- 来源选择 -->
      <div>
        <label class="mb-2 block text-caption font-medium text-body">练习来源</label>
        <div class="grid grid-cols-1 gap-2 sm:grid-cols-2">
          <button
            class="flex flex-col items-start gap-0.5 rounded-control border p-3 text-left transition-colors"
            :class="
              sourceType === 'past_exam'
                ? 'border-primary bg-primary-light'
                : 'border-line bg-surface hover:border-line-strong'
            "
            @click="sourceType = 'past_exam'"
          >
            <span
              class="flex items-center gap-1.5 text-body font-medium"
              :class="sourceType === 'past_exam' ? 'text-primary' : 'text-title'"
            >
              <el-icon :size="15"><Document /></el-icon>
              真题专项
            </span>
            <span class="text-caption text-muted">已授权原文、年份场次待核验的历年翻译题</span>
          </button>
          <button
            class="flex flex-col items-start gap-0.5 rounded-control border p-3 text-left transition-colors"
            :class="
              sourceType === 'mock'
                ? 'border-primary bg-primary-light'
                : 'border-line bg-surface hover:border-line-strong'
            "
            @click="sourceType = 'mock'"
          >
            <span
              class="flex items-center gap-1.5 text-body font-medium"
              :class="sourceType === 'mock' ? 'text-primary' : 'text-title'"
            >
              <el-icon :size="15"><MagicStick /></el-icon>
              原创模拟题
            </span>
            <span class="text-caption text-muted">平台按教材主题自撰，非真题</span>
          </button>
        </div>
      </div>

      <!-- 级别 -->
      <div>
        <label class="mb-2 block text-caption font-medium text-body">考试级别</label>
        <div class="grid grid-cols-1 gap-2 sm:grid-cols-2">
          <button
            class="flex items-center gap-1.5 rounded-control border px-3 py-2.5 text-left transition-colors"
            :class="
              examType === 'cet4'
                ? 'border-primary bg-primary-light text-primary'
                : 'border-line text-title hover:border-line-strong'
            "
            @click="examType = 'cet4'"
          >
            <el-icon :size="15"><Document /></el-icon>
            四级
          </button>
          <button
            class="flex items-center gap-1.5 rounded-control border px-3 py-2.5 text-left transition-colors"
            :class="
              examType === 'cet6'
                ? 'border-primary bg-primary-light text-primary'
                : 'border-line text-title hover:border-line-strong'
            "
            @click="examType = 'cet6'"
          >
            <el-icon :size="15"><TrendCharts /></el-icon>
            六级
          </button>
        </div>
        <button
          v-if="examType"
          type="button"
          class="mt-1.5 text-[12px] text-muted underline-offset-2 hover:text-primary"
          @click="examType = ''"
        >
          清除级别选择
        </button>
      </div>

      <!-- 主题 + 顺序 -->
      <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <div>
          <span class="mb-1.5 block text-[11px] text-muted">主题（可选）</span>
          <el-select v-model="topic" class="w-full" clearable placeholder="不限主题">
            <el-option
              v-for="t in topics"
              :key="t.code"
              :label="t.label"
              :value="t.code"
            />
          </el-select>
        </div>
        <div>
          <span class="mb-1.5 block text-[11px] text-muted">出题顺序</span>
          <el-select v-model="mode" class="w-full">
            <el-option label="顺序练习" value="sequential" />
            <el-option label="随机练习" value="random" />
          </el-select>
        </div>
      </div>

      <!-- 题量 -->
      <div>
        <label class="mb-1.5 block text-caption font-medium text-body">
          题量：{{ count }} 题
        </label>
        <el-slider v-model="count" :min="1" :max="50" :step="1" />
      </div>

      <el-button type="primary" size="large" :loading="loading" class="w-full" @click="start">
        开始练习
      </el-button>

      <p v-if="errorMessage" class="m-0 text-caption text-danger">{{ errorMessage }}</p>
    </section>

    <p class="m-0 text-[11px] leading-relaxed text-disabled">
      练习以本机浏览器的匿名标识保存，不做账号登录；提交后答案冻结，重新练习会生成独立记录，历史不会被覆盖。
    </p>
  </div>
</template>
