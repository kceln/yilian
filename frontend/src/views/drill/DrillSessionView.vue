<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { drillApi } from '@/api/modules/drill'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { DrillQuestion } from '@/types/drill'

const route = useRoute()
const router = useRouter()

const sessionId = computed(() => Number(route.query.id ?? 0))

const questions = ref<DrillQuestion[]>([])
const currentIndex = ref(0)
const loading = ref(true)
const errorMessage = ref('')

/** 每题已选答案与判分结果（本地缓存，提交后不可改） */
const answered = ref<Map<number, { chosen: string; correct: boolean }>>(new Map())
/** 已答但未在本地缓存答案的题（恢复会话时标记为已答，但答案已判） */
const pendingRestored = ref<Set<number>>(new Set())

const current = computed(() => questions.value[currentIndex.value] ?? null)
const total = computed(() => questions.value.length)
const answeredCount = computed(() => answered.value.size + pendingRestored.value.size)

const progressText = computed(() => `${answeredCount.value}/${total.value}`)
const progressPercent = computed(() =>
  total.value === 0 ? 0 : Math.round((answeredCount.value / total.value) * 100),
)

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await drillApi.session(sessionId.value)
    const data = response.data
    if (!data) throw new Error('练习会话不存在')
    questions.value = data.questions
    // 标记已答的题
    const restored = new Set<number>()
    for (const q of data.questions) {
      if (q.status === 'answered') restored.add(q.session_item_id)
    }
    pendingRestored.value = restored
    const firstUnanswered = data.questions.findIndex((q) => q.status !== 'answered')
    currentIndex.value = firstUnanswered >= 0 ? firstUnanswered : data.questions.length - 1
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '加载练习失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)

async function choose(q: DrillQuestion, optionText: string): Promise<void> {
  if (!q || answered.value.has(q.session_item_id)) return
  const eventId = `evt-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`
  try {
    const response = await drillApi.answer(sessionId.value, {
      session_item_id: q.session_item_id,
      client_event_id: eventId,
      chosen: optionText,
    })
    const data = response.data
    if (data) {
      answered.value.set(q.session_item_id, {
        chosen: optionText,
        correct: data.is_correct,
      })
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '提交答案失败'
  }
}

const currentAnswer = computed(() =>
  current.value ? answered.value.get(current.value.session_item_id) : undefined,
)

/** 当前题是否已答（含恢复的） */
const currentAnswered = computed(() =>
  current.value
    ? answered.value.has(current.value.session_item_id) ||
      pendingRestored.value.has(current.value.session_item_id)
    : false,
)

/** 当前题正确选项文本 */
const currentCorrectText = computed(() =>
  current.value ? current.value.options.find((o) => o.correct)?.text : undefined,
)

function optionClass(q: DrillQuestion, optionText: string): string {
  const ans = answered.value.get(q.session_item_id)
  if (!ans) return 'border-line bg-surface hover:border-primary'
  const correctOption = q.options.find((o) => o.correct)?.text
  if (optionText === correctOption) return 'border-primary bg-primary-light'
  if (optionText === ans.chosen && !ans.correct) return 'border-danger bg-danger-soft'
  return 'border-line bg-surface opacity-60'
}

function goPrev(): void {
  if (currentIndex.value > 0) currentIndex.value -= 1
}

function goNext(): void {
  if (currentIndex.value < total.value - 1) currentIndex.value += 1
}

function goTo(index: number): void {
  if (index >= 0 && index < total.value) currentIndex.value = index
}

function finish(): void {
  void router.push({ path: '/drill/result', query: { id: String(sessionId.value) } })
}

const allAnswered = computed(() => answeredCount.value >= total.value)

const typeLabel = computed(() => {
  const t = current.value?.type
  if (t === 'en_to_zh') return '英译中'
  if (t === 'zh_to_en') return '中译英'
  if (t === 'meaning_choice') return '词义辨析'
  if (t === 'collocation') return '词组搭配'
  return '专项练习'
})
</script>

<template>
  <div class="mx-auto flex w-full max-w-2xl flex-col gap-4">
    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="练习加载失败"
      :description="errorMessage"
      @retry="load"
    >
      <template #actions>
        <el-button @click="router.push('/drill')">返回练习首页</el-button>
      </template>
    </StatePlaceholder>

    <template v-else-if="current">
      <!-- 顶部进度 -->
      <header
        class="flex items-center justify-between gap-3 rounded-card border border-line bg-surface px-5 py-3 shadow-card"
      >
        <span class="text-caption text-muted">进度 {{ progressText }}</span>
        <div class="h-1.5 flex-1 overflow-hidden rounded-pill bg-brand-50">
          <div
            class="h-full rounded-pill bg-primary transition-all"
            :style="{ width: `${progressPercent}%` }"
          />
        </div>
        <el-button text size="small" @click="router.push('/drill')">退出</el-button>
      </header>

      <!-- 题目卡片 -->
      <section class="rounded-card border border-line bg-surface p-6 shadow-card">
        <div class="mb-4 flex items-center gap-2">
          <span class="rounded-pill bg-brand-50 px-2.5 py-1 text-caption text-muted">
            {{ typeLabel }}
          </span>
          <span class="text-caption text-muted">{{ current.prompt_hint }}</span>
        </div>

        <p class="m-0 break-words text-[1.75rem] font-semibold leading-snug text-title">
          {{ current.prompt }}
        </p>
        <p v-if="current.prompt_phonetic" class="mt-2 mb-0 text-body text-muted">
          {{ current.prompt_phonetic }}
        </p>

        <!-- 选项 -->
        <div class="mt-6 flex flex-col gap-2.5">
          <button
            v-for="opt in current.options"
            :key="opt.text"
            class="flex items-center justify-between gap-3 rounded-control border px-4 py-3 text-left transition-colors disabled:cursor-not-allowed"
            :class="optionClass(current, opt.text)"
            :disabled="Boolean(currentAnswer)"
            @click="choose(current, opt.text)"
          >
            <span class="break-words text-body text-title">{{ opt.text }}</span>
            <span
              v-if="currentAnswer && opt.correct"
              class="shrink-0 text-caption font-medium text-primary"
            >
              正确
            </span>
            <span
              v-else-if="currentAnswer && opt.text === currentAnswer.chosen && !currentAnswer.correct"
              class="shrink-0 text-caption font-medium text-danger"
            >
              你的选择
            </span>
          </button>
        </div>

        <!-- 判分反馈 -->
        <div v-if="currentAnswer" class="mt-5 rounded-control bg-brand-50 p-4">
          <p class="m-0 text-body font-medium" :class="currentAnswer.correct ? 'text-primary' : 'text-danger'">
            {{ currentAnswer.correct ? '回答正确' : '回答错误' }}
          </p>
          <p v-if="!currentAnswer.correct" class="mt-1.5 mb-0 text-body text-title">
            正确答案：{{ currentCorrectText }}
          </p>
        </div>
        <!-- 恢复的已答题提示 -->
        <div v-else-if="currentAnswered" class="mt-5 rounded-control bg-brand-50 p-4">
          <p class="m-0 text-caption text-muted">该题已作答，答案在结果页查看。</p>
        </div>
      </section>

      <!-- 上一题 / 下一题 -->
      <footer class="flex items-center justify-between gap-3">
        <el-button :disabled="currentIndex === 0" @click="goPrev">上一题</el-button>

        <div class="flex flex-wrap gap-1">
          <button
            v-for="(q, i) in questions"
            :key="q.session_item_id"
            class="h-2 w-2 rounded-pill transition-colors"
            :class="
              answered.has(q.session_item_id) || pendingRestored.has(q.session_item_id)
                ? 'bg-primary'
                : i === currentIndex
                  ? 'bg-primary-light'
                  : 'bg-brand-100'
            "
            :title="`第 ${i + 1} 题`"
            @click="goTo(i)"
          />
        </div>

        <div class="flex gap-2">
          <el-button v-if="currentIndex < total - 1" type="primary" @click="goNext">
            下一题
          </el-button>
          <el-button v-else-if="allAnswered" type="primary" @click="finish">
            查看结果
          </el-button>
          <el-button v-else type="primary" disabled>最后一题</el-button>
        </div>
      </footer>

      <p class="m-0 text-center text-caption text-muted">
        选择后立即判分，提交后不可修改；答错的词会自动进入错词本。
      </p>
    </template>
  </div>
</template>
