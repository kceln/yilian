<script setup lang="ts">
import {
  ArrowLeft,
  Check,
  Clock,
  Document,
  Link,
  Loading,
  RefreshRight,
  WarningFilled,
} from '@element-plus/icons-vue'
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { onBeforeRouteLeave, useRoute } from 'vue-router'

import { practiceApi } from '@/api/modules/practice'
import { saveAttemptDraft, startPracticeAttempt } from '@/services/local/practiceService'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import QuestionBadges from '@/components/practice/QuestionBadges.vue'
import type {
  AttemptOut,
  PrivateMaterialNotice,
  QuestionDetail,
} from '@/types/practice'
import { formatDateTime, formatTime } from '@/utils/datetime'
import { normalizeChinese, normalizeEnglish } from '@/utils/text'

const route = useRoute()

const question = ref<QuestionDetail | null>(null)
const loading = ref(true)
const errorMessage = ref('')

/**
 * 私人材料模式。
 *
 * 同一个组件服务两条路由：公开题目 `/practice/questions/:slug` 与
 * 私人材料 `/practice/mine/:slug`。差别只在于取数接口和顶部声明，
 * 练习、草稿、提交、批改的逻辑完全共用——私人题不该有第二套练习流程。
 */
const isPrivate = computed(() => route.name === 'practice-private-question')
const privateNotice = ref<PrivateMaterialNotice | null>(null)

const answer = ref('')
const attemptId = ref<number | null>(null)
const attemptStatus = ref<'draft' | 'submitted' | null>(null)
const startedAt = ref<string | null>(null)
const submittedAt = ref<string | null>(null)

const saving = ref(false)
const submitting = ref(false)
const saveError = ref('')
const lastSavedAt = ref<string | null>(null)
/** 最近一次成功写入数据库的内容，用于判断是否还有未保存的改动 */
const lastSavedText = ref('')

const isSubmitted = computed(() => attemptStatus.value === 'submitted')
const isDirty = computed(
  () => !isSubmitted.value && answer.value !== lastSavedText.value,
)
const wordCount = computed(() => {
  const text = answer.value.trim()
  return text ? text.split(/\s+/).length : 0
})
const charCount = computed(() => answer.value.replace(/\s/g, '').length)
const hasDraft = computed(() => attemptId.value !== null && !isSubmitted.value)

/** 原文与译文在内容文件里按行折行，展示前合并成自然段落 */
const chineseBody = computed(() => normalizeChinese(question.value?.chinese_text))
const referenceBody = computed(() =>
  normalizeEnglish(question.value?.reference_translation),
)

let saveTimer: number | undefined

function applyAttempt(attempt: AttemptOut): void {
  attemptId.value = attempt.id
  attemptStatus.value = attempt.status
  answer.value = attempt.answer_text
  startedAt.value = attempt.started_at
  submittedAt.value = attempt.submitted_at
  lastSavedText.value = attempt.answer_text
  lastSavedAt.value = attempt.updated_at
}

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const slug = String(route.params.slug)
    let data: QuestionDetail | null

    if (isPrivate.value) {
      const response = await practiceApi.privateDetail(slug)
      privateNotice.value = response.data?.notice ?? null
      data = response.data?.question ?? null
    } else {
      const response = await practiceApi.detail(slug)
      privateNotice.value = null
      data = response.data
    }

    if (!data) throw new Error('题目数据为空')
    question.value = data

    if (data.active_attempt) {
      applyAttempt(data.active_attempt)
    } else {
      // 没有草稿时保持空白，不自动建记录，避免每次打开页面就多一条空草稿
      attemptId.value = null
      attemptStatus.value = null
      answer.value = ''
      lastSavedText.value = ''
    }
  } catch (error) {
    question.value = null
    errorMessage.value = error instanceof Error ? error.message : '加载题目失败'
  } finally {
    loading.value = false
  }
}

/** 保存草稿：没有记录时先创建，有记录时更新 */
async function saveNow(): Promise<boolean> {
  if (!question.value || isSubmitted.value) return false
  if (attemptId.value === null && !answer.value.trim()) return false
  if (!isDirty.value && attemptId.value !== null) return true

  saving.value = true
  saveError.value = ''
  const wasNew = attemptId.value === null
  try {
    let result
    if (attemptId.value === null) {
      result = await practiceApi.startAttempt(question.value.slug, answer.value)
    } else {
      result = await practiceApi.saveDraft(attemptId.value, answer.value)
    }
    const data = result.data
    if (!data) throw new Error('保存结果为空')
    applyAttempt(data)
    // 新建记录后本地补一次计数，不需要为了一个数字再请求一次详情
    if (wasNew && question.value) {
      question.value.my_attempt_count += 1
    }
    return true
  } catch (error) {
    saveError.value = error instanceof Error ? error.message : '草稿保存失败'
    return false
  } finally {
    saving.value = false
  }
}

function scheduleSave(): void {
  if (isSubmitted.value) return
  window.clearTimeout(saveTimer)
  saveTimer = window.setTimeout(() => {
    void saveNow()
  }, 1200)
}

function handleInput(value: string): void {
  answer.value = value
  scheduleSave()
}

async function handleSubmit(): Promise<void> {
  if (!answer.value.trim()) {
    ElMessage.warning('译文还是空的，写几句再提交')
    return
  }
  if (!question.value) return

  submitting.value = true
  window.clearTimeout(saveTimer)
  try {
    // 先确保记录存在且内容已落库，再切状态，避免「提交了但内容是旧的」
    if (attemptId.value === null) {
      const created = await practiceApi.startAttempt(question.value.slug, answer.value)
      if (!created.data) throw new Error('创建练习记录失败')
      applyAttempt(created.data)
    }
    const result = await practiceApi.submit(attemptId.value as number, answer.value)
    if (!result.data) throw new Error('提交结果为空')
    applyAttempt(result.data)
    ElMessage.success('已提交，练习记录已保存')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '提交失败，请重试')
  } finally {
    submitting.value = false
  }
}

/** 重新练习：新建一条记录，历史提交保留 */
async function handleRestart(): Promise<void> {
  if (!question.value) return
  submitting.value = true
  try {
    const result = await practiceApi.startAttempt(question.value.slug)
    if (!result.data) throw new Error('创建练习记录失败')
    attemptId.value = result.data.id
    attemptStatus.value = 'draft'
    answer.value = ''
    startedAt.value = result.data.started_at
    submittedAt.value = null
    lastSavedText.value = ''
    lastSavedAt.value = result.data.updated_at
    ElMessage.success('已开始新一轮练习，上次提交的记录已保留')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '无法开始新一轮练习')
  } finally {
    submitting.value = false
  }
}

/** 关闭 / 刷新页面前同步落盘一次（纯前端 localStorage 同步写，可靠） */
function handleBeforeUnload(): void {
  if (!isDirty.value || !question.value) return
  if (isSubmitted.value) return
  try {
    if (attemptId.value === null) {
      if (answer.value.trim()) {
        startPracticeAttempt(question.value.slug, answer.value)
      }
    } else {
      saveAttemptDraft(attemptId.value, answer.value)
    }
  } catch {
    // 页面即将关闭，静默忽略保存失败
  }
}

/**
 * 同一个组件被公开题与私人题两条路由复用，路由参数一变，实例会被复用
 * 而不是重新挂载。不主动清空再取数，页面会停在上一道题的内容上——
 * 地址栏已经换了，内容还是旧的，这种错觉比报错更难发现。
 */
function resetEditor(): void {
  question.value = null
  errorMessage.value = ''
  privateNotice.value = null
  answer.value = ''
  attemptId.value = null
  attemptStatus.value = null
  startedAt.value = null
  submittedAt.value = null
  lastSavedAt.value = null
  lastSavedText.value = ''
  saveError.value = ''
}

watch(
  () => `${String(route.name ?? '')}|${String(route.params.slug ?? '')}`,
  (next, prev) => {
    if (!prev || next === prev) return
    window.clearTimeout(saveTimer)
    resetEditor()
    loading.value = true
    void load()
  },
)

onMounted(() => {
  void load()
  window.addEventListener('beforeunload', handleBeforeUnload)
})

onBeforeUnmount(() => {
  window.clearTimeout(saveTimer)
  window.removeEventListener('beforeunload', handleBeforeUnload)
})

/** 切换路由前等待保存完成，尽量不让用户丢内容 */
onBeforeRouteLeave(async () => {
  window.clearTimeout(saveTimer)
  if (isDirty.value) {
    await saveNow()
  }
  return true
})
</script>

<template>
  <div class="flex flex-col gap-4">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <RouterLink
        :to="isPrivate ? '/practice/mine' : '/practice/questions'"
        class="inline-flex items-center gap-1 text-caption text-muted no-underline transition-colors hover:text-primary"
      >
        <el-icon :size="13"><ArrowLeft /></el-icon>
        {{ isPrivate ? '返回私人材料' : '返回题目列表' }}
      </RouterLink>
      <RouterLink
        v-if="question && question.my_attempt_count > 0"
        to="/practice/attempts"
        class="text-caption text-primary no-underline hover:underline"
      >
        我的练习记录（本题 {{ question.my_attempt_count }} 次）
      </RouterLink>
    </div>

    <div
      v-if="isPrivate && privateNotice"
      class="flex items-start gap-2 rounded-control border border-warning/30 bg-warning-soft px-3 py-3"
    >
      <el-icon class="mt-0.5 shrink-0 text-warning" :size="15">
        <WarningFilled />
      </el-icon>
      <div class="text-[12px] leading-relaxed text-warning">
        <strong>{{ privateNotice.heading }}</strong>
        <p
          v-for="(line, index) in privateNotice.paragraphs"
          :key="index"
          class="mt-1"
        >
          {{ line }}
        </p>
      </div>
    </div>

    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="题目加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <div
      v-else-if="question"
      class="grid gap-4 xl:grid-cols-[minmax(0,1fr)_320px] xl:items-start"
    >
      <!-- 主区域 -->
      <div class="flex min-w-0 flex-col gap-4">
        <!-- 题目 -->
        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-6"
          aria-label="题目原文"
        >
          <h1 class="m-0 text-h1 font-semibold leading-snug text-title">
            {{ question.title }}
          </h1>
          <div class="mt-3">
            <QuestionBadges
              :exam-type-label="question.exam_type_label"
              :source-type="question.source_type"
              :source-type-label="question.source_type_label"
              :exam-year="question.exam_year"
              :exam-session="question.exam_session"
              :topic-label="question.topic_label"
              :difficulty="question.difficulty"
              :difficulty-label="question.difficulty_label"
              :char-count="question.char_count"
            />
          </div>

          <p class="mt-2 mb-0 text-[11px] text-muted">
            请把下面这段中文译成英文，注意术语与句式；参考译文在提交后提供。
          </p>

          <div
            class="mt-4 rounded-control border border-line bg-brand-50/50 p-4 text-[15px] leading-[1.9] text-title sm:p-5"
          >
            <p class="m-0">
              {{ chineseBody }}
            </p>
          </div>
        </section>

        <!-- 作答 -->
        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-6"
          aria-label="翻译作答"
        >
          <div class="flex flex-wrap items-center justify-between gap-2">
            <h2 class="m-0 text-h3 font-semibold text-title">我的译文</h2>
            <span
              class="rounded-pill bg-brand-50 px-2.5 py-1 text-[11px] text-muted"
            >
              {{ wordCount }} 词 · {{ charCount }} 字符
            </span>
          </div>

          <el-input
            :model-value="answer"
            type="textarea"
            :rows="10"
            class="mt-3"
            :disabled="isSubmitted"
            resize="vertical"
            placeholder="在这里输入你的英文译文。输入后会自动保存草稿，刷新页面不会丢失。"
            aria-label="翻译输入区域"
            @update:model-value="handleInput"
          />

          <!-- 保存状态 -->
          <div class="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px]">
            <span v-if="saving" class="inline-flex items-center gap-1 text-muted">
              <el-icon class="animate-spin" :size="12"><Loading /></el-icon>
              正在保存…
            </span>
            <span
              v-else-if="saveError"
              class="inline-flex items-center gap-1 text-danger"
            >
              草稿保存失败：{{ saveError }}
            </span>
            <span
              v-else-if="hasDraft && lastSavedAt"
              class="inline-flex items-center gap-1 text-success"
            >
              <el-icon :size="12"><Check /></el-icon>
              草稿已保存 {{ formatTime(lastSavedAt) }}
            </span>
            <span v-else-if="!isSubmitted" class="text-muted">
              {{ answer.trim() ? '稍后自动保存' : '尚未输入内容，不会生成空草稿' }}
            </span>

            <span class="inline-flex items-center gap-1 text-muted">
              <el-icon :size="12"><Clock /></el-icon>
              开始时间：{{ startedAt ? formatDateTime(startedAt) : '输入后开始' }}
            </span>

            <button
              v-if="!isSubmitted && answer.trim()"
              type="button"
              class="ml-auto rounded-pill border border-line px-2.5 py-1 text-[11px] text-primary transition-colors hover:bg-brand-50 disabled:opacity-50"
              :disabled="saving"
              @click="saveNow"
            >
              立即保存草稿
            </button>
          </div>

          <!-- 操作 -->
          <div
            class="mt-4 flex flex-wrap items-center gap-2 border-t border-line pt-4"
          >
            <template v-if="!isSubmitted">
              <el-button
                type="primary"
                :loading="submitting"
                @click="handleSubmit"
              >
                提交练习
              </el-button>
              <span class="text-[11px] text-muted">
                提交后会生成一条独立记录，可随时查看，不会被覆盖。
              </span>
            </template>

            <template v-else>
              <span
                class="inline-flex items-center gap-1 rounded-pill bg-success-soft px-3 py-1 text-caption font-medium text-success"
              >
                <el-icon :size="13"><Check /></el-icon>
                已于 {{ formatDateTime(submittedAt) }} 提交
              </span>
              <el-button :loading="submitting" @click="handleRestart">
                <el-icon class="mr-1"><RefreshRight /></el-icon>
                再练一次
              </el-button>
              <RouterLink
                v-if="attemptId"
                :to="`/practice/attempts/${attemptId}`"
                class="text-caption text-primary no-underline hover:underline"
              >
                查看这条记录
              </RouterLink>
            </template>
          </div>
        </section>

        <!-- 参考译文 -->
        <section
          v-if="isSubmitted"
          class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-6"
          aria-label="参考译文"
        >
          <h2 class="m-0 text-h3 font-semibold text-title">参考译文</h2>

          <template v-if="question.reference_available && question.reference_translation">
            <p class="mt-3 mb-0 text-[14px] leading-[1.9] text-body">
              {{ referenceBody }}
            </p>
            <p class="mt-3 mb-0 text-[11px] text-muted">
              译文不唯一，这里只是其中一种合理译法，可对照检查术语与句式。
            </p>
          </template>

          <p
            v-else
            class="mt-3 mb-0 rounded-control border border-dashed border-line-strong bg-brand-50/60 px-3 py-3 text-[12px] leading-relaxed text-muted"
          >
            {{ question.reference_notice ?? '该题暂未提供参考译文。' }}
          </p>
        </section>
      </div>

      <!-- 侧栏 -->
      <aside class="flex min-w-0 flex-col gap-4">
        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card"
          aria-label="题目来源"
        >
          <h2 class="m-0 flex items-center gap-1.5 text-h3 font-semibold text-title">
            <el-icon :size="15" class="text-muted"><Document /></el-icon>
            来源信息
          </h2>

          <dl class="mt-3 flex flex-col gap-2 text-[12px]">
            <div class="flex items-start justify-between gap-3">
              <dt class="m-0 shrink-0 text-muted">来源</dt>
              <dd class="m-0 text-right text-title">{{ question.source_name }}</dd>
            </div>
            <div class="flex items-start justify-between gap-3">
              <dt class="m-0 shrink-0 text-muted">核验状态</dt>
              <dd class="m-0 text-right">
                <span
                  class="rounded-pill px-2 py-0.5 text-[11px]"
                  :class="
                    question.verification_status === 'verified'
                      ? 'bg-success-soft text-success'
                      : 'bg-warning-soft text-warning'
                  "
                >
                  {{ question.verification_label }}
                </span>
              </dd>
            </div>
            <div class="flex items-start justify-between gap-3">
              <dt class="m-0 shrink-0 text-muted">授权状态</dt>
              <dd class="m-0 text-right">
                <span
                  class="rounded-pill bg-brand-50 px-2 py-0.5 text-[11px] text-body"
                >
                  {{ question.authorization_label }}
                </span>
              </dd>
            </div>
          </dl>

          <p class="mt-3 mb-0 text-[12px] leading-relaxed text-body">
            {{ question.source_description }}
          </p>

          <p
            v-if="question.verification_note"
            class="mt-2 mb-0 text-[11px] leading-relaxed text-muted"
          >
            核验依据：{{ question.verification_note }}
          </p>
          <p
            v-if="question.authorization_note"
            class="mt-1.5 mb-0 text-[11px] leading-relaxed text-muted"
          >
            授权说明：{{ question.authorization_note }}
          </p>

          <a
            v-if="question.source_url"
            :href="question.source_url"
            target="_blank"
            rel="noopener noreferrer"
            class="mt-3 inline-flex items-center gap-1 text-[12px] text-primary no-underline hover:underline"
          >
            <el-icon :size="12"><Link /></el-icon>
            查看来源页面
          </a>

          <p
            v-if="question.authorization_status === 'internal_only'"
            class="mt-3 mb-0 rounded-control bg-info-soft px-3 py-2 text-[11px] leading-relaxed text-info"
          >
            本题仅限本站内部学习使用，不对外传播。
          </p>
        </section>

        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card"
          aria-label="练习信息"
        >
          <h2 class="m-0 text-h3 font-semibold text-title">练习信息</h2>
          <dl class="mt-3 flex flex-col gap-2 text-[12px]">
            <div class="flex items-center justify-between gap-3">
              <dt class="m-0 text-muted">本题已练习</dt>
              <dd class="m-0 text-title">{{ question.my_attempt_count }} 次</dd>
            </div>
            <div class="flex items-center justify-between gap-3">
              <dt class="m-0 text-muted">当前状态</dt>
              <dd class="m-0">
                <span
                  class="rounded-pill px-2 py-0.5 text-[11px]"
                  :class="
                    isSubmitted
                      ? 'bg-success-soft text-success'
                      : hasDraft
                        ? 'bg-warning-soft text-warning'
                        : 'bg-brand-50 text-muted'
                  "
                >
                  {{ isSubmitted ? '已提交' : hasDraft ? '草稿' : '未开始' }}
                </span>
              </dd>
            </div>
            <div v-if="attemptId" class="flex items-center justify-between gap-3">
              <dt class="m-0 text-muted">记录编号</dt>
              <dd class="m-0 text-title">#{{ attemptId }}</dd>
            </div>
            <div class="flex items-start justify-between gap-3">
              <dt class="m-0 shrink-0 text-muted">开始时间</dt>
              <dd class="m-0 text-right text-title">
                {{ startedAt ? formatDateTime(startedAt) : '—' }}
              </dd>
            </div>
          </dl>

          <p
            v-if="question.my_attempt_count > 0 && !hasDraft && !isSubmitted"
            class="mt-3 mb-0 rounded-control bg-brand-50 px-3 py-2 text-[11px] leading-relaxed text-muted"
          >
            你之前已提交过本题，历史记录保留在练习记录里；需要重写可以点「再练一次」。
          </p>
        </section>
      </aside>
    </div>
  </div>
</template>
