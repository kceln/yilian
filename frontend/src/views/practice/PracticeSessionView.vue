<script setup lang="ts">
import {
  ArrowLeft,
  ArrowRight,
  Check,
  Loading,
  RefreshRight,
} from '@element-plus/icons-vue'
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { onBeforeRouteLeave, useRoute, useRouter } from 'vue-router'

import { practiceSessionApi } from '@/api/modules/practiceSession'
import { sendKeepaliveJson } from '@/api/request'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { PracticeSelfRating, PracticeSessionOut } from '@/types/practiceSession'
import { normalizeChinese, normalizeEnglish } from '@/utils/text'

const route = useRoute()
const router = useRouter()

const session = ref<PracticeSessionOut | null>(null)
const loading = ref(true)
const errorMessage = ref('')

const currentIndex = ref(0)
const answer = ref('')
const saving = ref(false)
const submitting = ref(false)
const saveError = ref('')
const lastSavedText = ref('')
const lastSavedAt = ref<string | null>(null)

const current = computed(() => session.value?.items[currentIndex.value] ?? null)
const isSubmitted = computed(() => current.value?.submitted ?? false)
const isDirty = computed(() => !isSubmitted.value && answer.value !== lastSavedText.value)
const total = computed(() => session.value?.total ?? 0)
const answered = computed(() => session.value?.answered ?? 0)

const chineseBody = computed(() => normalizeChinese(current.value?.chinese_text))
const referenceBody = computed(() => normalizeEnglish(current.value?.reference_translation))

let saveTimer: number | undefined

function applyItemDraft(): void {
  const item = current.value
  if (!item) return
  answer.value = item.draft
  lastSavedText.value = item.draft
}

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const id = Number(route.query.id)
    const response = await practiceSessionApi.session(id)
    if (!response.data) throw new Error('会话数据为空')
    session.value = response.data
    // 定位到第一道未提交的题
    const idx = response.data.items.findIndex((i) => !i.submitted)
    currentIndex.value = idx >= 0 ? idx : 0
    applyItemDraft()
  } catch (error) {
    session.value = null
    errorMessage.value = error instanceof Error ? error.message : '加载练习失败'
  } finally {
    loading.value = false
  }
}

function switchTo(index: number): void {
  if (index < 0 || index >= total.value) return
  window.clearTimeout(saveTimer)
  // 切题前尽力保存当前草稿
  if (isDirty.value) void saveNow()
  currentIndex.value = index
  applyItemDraft()
}

async function saveNow(): Promise<boolean> {
  const item = current.value
  if (!item || !session.value || isSubmitted.value) return false
  if (!isDirty.value) return true

  saving.value = true
  saveError.value = ''
  try {
    const result = await practiceSessionApi.saveDraft(
      session.value.session_id,
      item.session_item_id,
      answer.value,
    )
    if (!result.data) throw new Error('保存结果为空')
    item.draft = answer.value
    lastSavedText.value = answer.value
    item.status = result.data.status
    lastSavedAt.value = result.data.submitted_at ?? new Date().toISOString()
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

async function handleSubmit(rating: PracticeSelfRating): Promise<void> {
  const item = current.value
  if (!item || !session.value) return
  if (!answer.value.trim()) {
    ElMessage.warning('译文还是空的，写几句再提交')
    return
  }
  submitting.value = true
  window.clearTimeout(saveTimer)
  try {
    const result = await practiceSessionApi.submit(
      session.value.session_id,
      item.session_item_id,
      answer.value,
      rating,
    )
    if (!result.data) throw new Error('提交结果为空')
    item.submitted = true
    item.status = 'submitted'
    item.self_rating = result.data.self_rating
    item.reference_translation = await fetchReference(item)
    item.reference_available = true
    session.value.answered = Math.min(session.value.answered + 1, total.value)
    lastSavedText.value = answer.value
    ElMessage.success('已提交，答案已冻结')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '提交失败，请重试')
  } finally {
    submitting.value = false
  }
}

/** 提交后拉取该题参考译文（受授权控制） */
async function fetchReference(item: NonNullable<PracticeSessionOut['items'][number]>): Promise<string | null> {
  try {
    const resp = await practiceSessionApi.session(session.value!.session_id)
    const refreshed = resp.data?.items.find((i) => i.session_item_id === item.session_item_id)
    if (refreshed) {
      item.reference_translation = refreshed.reference_translation
      item.reference_available = refreshed.reference_available
      item.reference_notice = refreshed.reference_notice
      return refreshed.reference_translation
    }
  } catch {
    // 拉取失败不阻塞，提交已成功
  }
  return null
}

/** 重新练习整组：生成独立新会话 */
async function handleRetry(): Promise<void> {
  if (!session.value) return
  submitting.value = true
  try {
    const result = await practiceSessionApi.start({
      source_type: session.value.source_type,
      exam_type: session.value.exam_type,
      topic: session.value.topic,
      mode: session.value.mode,
      question_ids: session.value.items.map((i) => i.question_id),
    })
    if (!result.data) throw new Error('创建会话失败')
    ElMessage.success('已生成新的练习会话')
    void router.push({ path: '/practice-sessions/session', query: { id: String(result.data.session_id) } })
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '无法重新练习')
  } finally {
    submitting.value = false
  }
}

function handleBeforeUnload(): void {
  const item = current.value
  if (!isDirty.value || !item || !session.value) return
  sendKeepaliveJson(
    `/practice-sessions/sessions/${session.value.session_id}/drafts`,
    { session_item_id: item.session_item_id, translation: answer.value },
  )
}

onMounted(() => {
  void load()
  window.addEventListener('beforeunload', handleBeforeUnload)
})

onBeforeUnmount(() => {
  window.clearTimeout(saveTimer)
  window.removeEventListener('beforeunload', handleBeforeUnload)
})

onBeforeRouteLeave(async () => {
  window.clearTimeout(saveTimer)
  if (isDirty.value) await saveNow()
  return true
})
</script>

<template>
  <div class="flex flex-col gap-4">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <RouterLink
        to="/practice-sessions"
        class="inline-flex items-center gap-1 text-caption text-muted no-underline transition-colors hover:text-primary"
      >
        <el-icon :size="13"><ArrowLeft /></el-icon>
        返回真题专项练习
      </RouterLink>
      <span class="rounded-pill bg-primary-pale px-2.5 py-1 text-caption font-medium text-primary">
        进度 {{ answered }}/{{ total }}
      </span>
    </div>

    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="练习加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <div v-else-if="session && current" class="grid gap-4 xl:grid-cols-[minmax(0,1fr)_320px] xl:items-start">
      <!-- 主区域 -->
      <div class="flex min-w-0 flex-col gap-4">
        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-6"
          aria-label="题目原文"
        >
          <div class="flex items-center justify-between gap-2">
            <h1 class="m-0 text-h3 font-semibold text-title">
              第 {{ currentIndex + 1 }} 题 · {{ current.title }}
            </h1>
            <span
              v-if="current.source_type === 'past_exam' && current.exam_session"
              class="shrink-0 rounded-pill bg-warning-soft px-2 py-0.5 text-[11px] text-warning"
            >
              {{ current.exam_session }}（待核验）
            </span>
          </div>

          <p class="mt-2 mb-0 text-[11px] text-muted">
            请把下面这段中文译成英文；提交后冻结答案，可对照参考译文（如已授权）并自评。
          </p>

          <div
            class="mt-4 rounded-control border border-line bg-brand-50/50 p-4 text-[15px] leading-[1.9] text-title sm:p-5"
          >
            <p class="m-0">{{ chineseBody }}</p>
          </div>
        </section>

        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-6"
          aria-label="翻译作答"
        >
          <div class="flex flex-wrap items-center justify-between gap-2">
            <h2 class="m-0 text-h3 font-semibold text-title">我的译文</h2>
            <span class="rounded-pill bg-brand-50 px-2.5 py-1 text-[11px] text-muted">
              {{ answer.trim() ? answer.trim().split(/\s+/).length : 0 }} 词
            </span>
          </div>

          <el-input
            :model-value="answer"
            type="textarea"
            :rows="10"
            class="mt-3"
            :disabled="isSubmitted"
            resize="vertical"
            placeholder="在这里输入你的英文译文。输入后会自动保存草稿。"
            aria-label="翻译输入区域"
            @update:model-value="handleInput"
          />

          <div class="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px]">
            <span v-if="saving" class="inline-flex items-center gap-1 text-muted">
              <el-icon class="animate-spin" :size="12"><Loading /></el-icon>
              正在保存…
            </span>
            <span v-else-if="saveError" class="text-danger">草稿保存失败：{{ saveError }}</span>
            <span v-else-if="!isSubmitted && answer.trim()" class="text-muted">草稿自动保存中</span>
            <span v-if="isSubmitted" class="inline-flex items-center gap-1 text-success">
              <el-icon :size="12"><Check /></el-icon>
              已提交，答案已冻结
            </span>
          </div>

          <!-- 操作 -->
          <div class="mt-4 flex flex-wrap items-center gap-2 border-t border-line pt-4">
            <template v-if="!isSubmitted">
              <el-button type="primary" :loading="submitting" @click="handleSubmit('mastered')">
                提交 · 掌握
              </el-button>
              <el-button :loading="submitting" @click="handleSubmit('understood')">
                提交 · 基本理解
              </el-button>
              <el-button type="warning" plain :loading="submitting" @click="handleSubmit('need_review')">
                提交 · 需要复习
              </el-button>
            </template>
            <template v-else>
              <span class="rounded-pill bg-success-soft px-3 py-1 text-caption font-medium text-success">
                已提交
                <template v-if="current.self_rating">
                  · {{ current.self_rating === 'mastered' ? '掌握' : current.self_rating === 'understood' ? '基本理解' : '需要复习' }}
                </template>
              </span>
            </template>
          </div>
        </section>

        <!-- 参考译文 -->
        <section v-if="isSubmitted" class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-6" aria-label="参考译文">
          <h2 class="m-0 text-h3 font-semibold text-title">参考译文</h2>
          <template v-if="current.reference_available && current.reference_translation">
            <p class="mt-3 mb-0 text-[14px] leading-[1.9] text-body">{{ referenceBody }}</p>
            <p class="mt-3 mb-0 text-[11px] text-muted">译文不唯一，这里只是其中一种合理译法。</p>
          </template>
          <p v-else class="mt-3 mb-0 rounded-control border border-dashed border-line-strong bg-brand-50/60 px-3 py-3 text-[12px] text-muted">
            {{ current.reference_notice ?? '该题暂未提供参考译文。' }}
          </p>
        </section>
      </div>

      <!-- 侧栏：进度与导航 -->
      <aside class="flex min-w-0 flex-col gap-4">
        <section class="rounded-card border border-line bg-surface p-4 shadow-card" aria-label="练习进度">
          <h2 class="m-0 text-h3 font-semibold text-title">练习进度</h2>
          <div class="mt-3 grid grid-cols-5 gap-1.5">
            <button
              v-for="(item, index) in session.items"
              :key="item.session_item_id"
              type="button"
              class="aspect-square rounded-[8px] border text-[12px] font-medium transition-colors"
              :class="
                index === currentIndex
                  ? 'border-primary bg-primary text-white'
                  : item.submitted
                    ? 'border-success-soft bg-success-soft text-success'
                    : 'border-line bg-surface text-muted hover:border-line-strong'
              "
              @click="switchTo(index)"
            >
              {{ index + 1 }}
            </button>
          </div>
          <p class="mt-2 mb-0 text-[11px] text-muted">已完成 {{ answered }} / {{ total }} 题</p>
        </section>

        <section class="rounded-card border border-line bg-surface p-4 shadow-card" aria-label="导航">
          <div class="flex items-center justify-between gap-2">
            <el-button :disabled="currentIndex === 0" @click="switchTo(currentIndex - 1)">
              <el-icon class="mr-1"><ArrowLeft /></el-icon>
              上一题
            </el-button>
            <el-button :disabled="currentIndex >= total - 1" @click="switchTo(currentIndex + 1)">
              下一题
              <el-icon class="ml-1"><ArrowRight /></el-icon>
            </el-button>
          </div>
          <div class="mt-3 flex flex-col gap-2">
            <RouterLink
              :to="{ path: '/practice-sessions/result', query: { id: String(session.session_id) } }"
              class="no-underline"
            >
              <el-button class="w-full">查看本次练习结果</el-button>
            </RouterLink>
            <el-button :loading="submitting" @click="handleRetry">
              <el-icon class="mr-1"><RefreshRight /></el-icon>
              重新练习整组
            </el-button>
          </div>
        </section>
      </aside>
    </div>
  </div>
</template>
