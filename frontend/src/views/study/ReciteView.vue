<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { studyApi } from '@/api/modules/study'
import { useStudySession } from '@/composables/useStudySession'
import type { AnswerOut, ReciteScope, SessionStartOut } from '@/types/study'

const router = useRouter()

const {
  current,
  revealed,
  submitting,
  result,
  answered,
  total,
  progressText,
  progressPercent,
  setCard,
  reveal,
  reset,
} = useStudySession()

/** 学习范围选择 */
const scope = ref<ReciteScope>({})
const count = ref(20)
const sessionId = ref<number | null>(null)

const loading = ref(false)
const errorMessage = ref('')

const examTypes = [
  { code: '', label: '全部词汇' },
  { code: 'cet4', label: '四级词汇' },
  { code: 'cet6', label: '六级词汇' },
]

const itemTypes = [
  { code: '', label: '全部类型' },
  { code: 'word', label: '单词' },
  { code: 'phrase', label: '词组' },
]

const topics = [
  { code: '', label: '不限主题' },
  { code: 'traditional_culture', label: '中国传统文化' },
  { code: 'traditional_festivals', label: '传统节日' },
  { code: 'food_culture', label: '饮食文化' },
  { code: 'architecture', label: '建筑文化' },
  { code: 'history', label: '历史与文化遗产' },
  { code: 'education', label: '教育' },
  { code: 'science_technology', label: '科技' },
  { code: 'economy', label: '经济' },
  { code: 'ecology_environment', label: '生态环境' },
  { code: 'social_life', label: '社会生活' },
]

/** 是否处于选择范围阶段（还没开始） */
const started = computed(() => sessionId.value !== null)

const hasScope = computed(
  () => Boolean(scope.value.exam_type) || Boolean(scope.value.topic) || Boolean(scope.value.item_type),
)

function buildScope(): ReciteScope | undefined {
  if (!hasScope.value) return undefined
  const s: ReciteScope = {}
  if (scope.value.exam_type) s.exam_type = scope.value.exam_type
  if (scope.value.topic) s.topic = scope.value.topic
  if (scope.value.item_type) s.item_type = scope.value.item_type
  return s
}

async function start(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await studyApi.startSession({
      kind: 'recite',
      scope: buildScope(),
      count: count.value,
    })
    applyStart(response.data)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '开始背诵失败'
  } finally {
    loading.value = false
  }
}

function applyStart(data: SessionStartOut | null): void {
  if (!data) return
  sessionId.value = data.session.id
  total.value = data.session.total
  answered.value = data.session.answered
  if (data.current) {
    setCard(data.current)
  } else {
    // 无可背词条
    current.value = null
  }
}

/** 显示答案 */
function handleReveal(): void {
  reveal()
}

/** 提交评分 */
async function submitRating(rating: 'forgot' | 'fuzzy' | 'known'): Promise<void> {
  if (!current.value || submitting.value || sessionId.value === null) return
  submitting.value = true
  try {
    const eventId = `evt-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`
    const response = await studyApi.answer(sessionId.value, {
      session_item_id: current.value.session_item_id,
      client_event_id: eventId,
      rating,
    })
    handleAnswer(response.data)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '提交失败，请重试'
  } finally {
    submitting.value = false
  }
}

function handleAnswer(data: AnswerOut | null): void {
  if (!data) return
  answered.value = data.progress.answered
  total.value = data.progress.total
  if (data.finished) {
    result.value = data.result
    current.value = null
    return
  }
  if (data.next) {
    setCard(data.next)
  } else {
    current.value = null
  }
}

/** 退出本次背诵 */
async function exit(): Promise<void> {
  if (sessionId.value !== null && !result.value) {
    try {
      await studyApi.abandon(sessionId.value)
    } catch {
      // 退出失败不阻塞
    }
  }
  void router.push('/recite')
  reset()
  sessionId.value = null
  loading.value = false
}

/** 再来一组 */
function restart(): void {
  reset()
  sessionId.value = null
  void start()
}

/** 键盘：空格显示答案，1/2/3 评分，Esc 退出 */
function onKeydown(e: KeyboardEvent): void {
  if (!started.value || result.value) return
  if (e.code === 'Space') {
    e.preventDefault()
    if (!revealed.value) handleReveal()
  } else if (revealed.value && !submitting.value) {
    if (e.key === '1') void submitRating('forgot')
    else if (e.key === '2') void submitRating('fuzzy')
    else if (e.key === '3') void submitRating('known')
  } else if (e.key === 'Escape') {
    void exit()
  }
}

onMounted(() => {
  window.addEventListener('keydown', onKeydown)
})
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <div class="flex min-h-[70vh] flex-col items-center justify-center py-6">
    <!-- 选择范围 -->
    <div v-if="!started" class="w-full max-w-xl">
      <section class="rounded-card border border-line bg-surface p-6 shadow-card">
        <h1 class="m-0 text-h1 font-semibold text-title">单词背诵</h1>
        <p class="mt-1.5 mb-0 text-[13px] text-muted">
          先显示英文，回忆后点击显示释义，再自评「认识 / 模糊 / 不认识」。
        </p>

        <div class="mt-5 flex flex-col gap-4">
          <div>
            <label class="mb-1.5 block text-caption font-medium text-body">考试级别</label>
            <el-select v-model="scope.exam_type" class="w-full" placeholder="选择范围">
              <el-option
                v-for="e in examTypes"
                :key="e.code"
                :label="e.label"
                :value="e.code"
              />
            </el-select>
          </div>

          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="mb-1.5 block text-caption font-medium text-body">词汇类型</label>
              <el-select v-model="scope.item_type" class="w-full" placeholder="类型">
                <el-option
                  v-for="t in itemTypes"
                  :key="t.code"
                  :label="t.label"
                  :value="t.code"
                />
              </el-select>
            </div>
            <div>
              <label class="mb-1.5 block text-caption font-medium text-body">主题</label>
              <el-select v-model="scope.topic" class="w-full" placeholder="主题">
                <el-option
                  v-for="t in topics"
                  :key="t.code"
                  :label="t.label"
                  :value="t.code"
                />
              </el-select>
            </div>
          </div>

          <div>
            <label class="mb-1.5 block text-caption font-medium text-body">
              本次学习数量：{{ count }} 个
            </label>
            <el-slider v-model="count" :min="5" :max="50" :step="5" />
          </div>

          <el-button
            type="primary"
            size="large"
            :loading="loading"
            class="mt-1 w-full"
            @click="start"
          >
            开始背诵
          </el-button>

          <p v-if="errorMessage" class="m-0 text-caption text-danger">
            {{ errorMessage }}
          </p>
        </div>
      </section>
    </div>

    <!-- 结果页 -->
    <div v-else-if="result" class="w-full max-w-lg">
      <section class="rounded-card border border-line bg-surface p-6 text-center shadow-card">
        <h1 class="m-0 text-h1 font-semibold text-title">本组完成</h1>
        <p class="mt-2 mb-0 text-[13px] text-muted">本次共学习 {{ result.total }} 个词条</p>

        <div class="mt-6 grid grid-cols-3 gap-3">
          <div class="rounded-card bg-primary-light p-4">
            <p class="m-0 text-[2rem] font-semibold text-primary">{{ result.known }}</p>
            <p class="mt-1 mb-0 text-caption text-primary">认识</p>
          </div>
          <div class="rounded-card bg-warning-soft p-4">
            <p class="m-0 text-[2rem] font-semibold text-warning">{{ result.fuzzy }}</p>
            <p class="mt-1 mb-0 text-caption text-warning">模糊</p>
          </div>
          <div class="rounded-card bg-danger-soft p-4">
            <p class="m-0 text-[2rem] font-semibold text-danger">{{ result.forgot }}</p>
            <p class="mt-1 mb-0 text-caption text-danger">不认识</p>
          </div>
        </div>

        <div class="mt-6 flex justify-center gap-3">
          <el-button @click="exit">返回</el-button>
          <el-button type="primary" @click="restart">再来一组</el-button>
        </div>
      </section>
    </div>

    <!-- 背诵卡片 -->
    <div v-else class="w-full max-w-2xl">
      <section class="rounded-card border border-line bg-surface shadow-card">
        <!-- 顶部进度 -->
        <header
          class="flex items-center justify-between gap-3 border-b border-line px-5 py-3"
        >
          <span class="text-caption text-muted">本组 {{ progressText }}</span>
          <div class="h-1.5 flex-1 overflow-hidden rounded-pill bg-brand-50">
            <div
              class="h-full rounded-pill bg-primary transition-all"
              :style="{ width: `${progressPercent}%` }"
            />
          </div>
          <el-button text size="small" @click="exit">退出</el-button>
        </header>

        <div
          v-if="current"
          class="flex cursor-pointer flex-col items-center justify-center px-6 py-14 text-center"
          @click="handleReveal"
        >
          <!-- 英文单词（最大字） -->
          <p class="m-0 break-words text-[3rem] font-semibold leading-tight text-title">
            {{ current.display_text }}
          </p>

          <p
            v-if="current.phonetic_us"
            class="mt-3 mb-0 text-body text-muted"
          >
            英 {{ current.phonetic_br || '—' }} · 美 {{ current.phonetic_us }}
          </p>

          <!-- 词性（显示答案前也可看，帮助回忆） -->
          <div v-if="!revealed && current.senses[0]" class="mt-4 flex gap-2">
            <span
              v-for="(sense, i) in current.senses"
              :key="i"
              class="rounded-pill bg-brand-50 px-2.5 py-1 text-caption text-muted"
            >
              {{ sense.pos ? sense.pos : '词组' }}
            </span>
          </div>

          <!-- 释义：默认隐藏，点击显示 -->
          <div v-if="revealed" class="mt-6 w-full max-w-lg">
            <ul class="m-0 flex list-none flex-col gap-2 p-0">
              <li
                v-for="(sense, i) in current.senses"
                :key="i"
                class="text-body text-title"
              >
                <span v-if="sense.pos" class="mr-1.5 text-caption text-primary">
                  {{ sense.pos }}
                </span>
                {{ sense.meaning }}
              </li>
            </ul>

            <div
              v-if="current.example"
              class="mt-4 rounded-control bg-brand-50 p-3.5 text-left"
            >
              <p class="m-0 text-[13px] leading-relaxed text-title">
                {{ current.example.en }}
              </p>
              <p class="mt-1 mb-0 text-caption text-muted">{{ current.example.zh }}</p>
            </div>

            <div v-if="current.collocations.length" class="mt-3 flex flex-wrap justify-center gap-1.5">
              <span
                v-for="(c, i) in current.collocations"
                :key="i"
                class="rounded-pill border border-line-strong px-2.5 py-1 text-caption text-muted"
              >
                {{ c.text }}
              </span>
            </div>
          </div>

          <!-- 未显示答案时的提示遮罩 -->
          <div
            v-if="!revealed"
            class="mt-8 rounded-pill bg-primary-light px-4 py-2 text-caption font-medium text-primary"
          >
            点击显示释义
          </div>
        </div>

        <!-- 评分按钮：显示答案后出现 -->
        <footer
          v-if="current && revealed"
          class="flex flex-col gap-3 border-t border-line px-5 py-4 sm:flex-row sm:justify-center"
        >
          <el-button
            size="large"
            :loading="submitting"
            class="flex-1 sm:max-w-40"
            @click="submitRating('forgot')"
          >
            不认识
          </el-button>
          <el-button
            size="large"
            :loading="submitting"
            class="flex-1 sm:max-w-40"
            @click="submitRating('fuzzy')"
          >
            模糊
          </el-button>
          <el-button
            type="primary"
            size="large"
            :loading="submitting"
            class="flex-1 sm:max-w-40"
            @click="submitRating('known')"
          >
            认识
          </el-button>
        </footer>
      </section>

      <p class="mt-3 text-center text-caption text-muted">
        空格显示释义 · 1/2/3 评分 · Esc 退出
      </p>
    </div>
  </div>
</template>
