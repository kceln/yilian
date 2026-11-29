<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { sentenceApi } from '@/api/modules/sentence'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { SentenceSelfRating, SentenceSessionOut } from '@/types/sentence'

const route = useRoute()
const router = useRouter()

const sessionId = Number(route.query.id)
const session = ref<SentenceSessionOut | null>(null)
const loading = ref(true)
const errorMessage = ref('')
const currentIndex = ref(0)

const currentAnswer = ref('')
const saving = ref(false)
const savedHint = ref(false)
const submitting = ref(false)

let saveTimer: ReturnType<typeof setTimeout> | null = null

const items = computed(() => session.value?.items ?? [])
const current = computed(() => items.value[currentIndex.value] ?? null)
const isEnToZh = computed(() => session.value?.direction === 'en_to_zh')
const answeredCount = computed(() => items.value.filter((i) => i.submitted).length)

const selfRatings: Array<{ code: SentenceSelfRating; label: string; desc: string }> = [
  { code: 'mastered', label: '掌握', desc: '能准确翻译，用词得当' },
  { code: 'understood', label: '基本理解', desc: '大意正确，个别表达有偏差' },
  { code: 'need_review', label: '需要复习', desc: '翻译困难，需要再看参考译文' },
]

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await sentenceApi.session(sessionId)
    session.value = response.data
    const firstPending = session.value?.items.findIndex((i) => !i.submitted)
    currentIndex.value = firstPending !== undefined && firstPending >= 0 ? firstPending : 0
    currentAnswer.value = current.value?.draft ?? ''
  } catch (error) {
    session.value = null
    errorMessage.value = error instanceof Error ? error.message : '加载练习失败'
  } finally {
    loading.value = false
  }
}

function goTo(index: number): void {
  void flushDraft()
  if (index >= 0 && index < items.value.length) {
    currentIndex.value = index
    currentAnswer.value = current.value?.draft ?? ''
  }
}

function scheduleSave(): void {
  savedHint.value = false
  if (saveTimer) clearTimeout(saveTimer)
  saveTimer = setTimeout(() => void flushDraft(), 800)
}

async function flushDraft(): Promise<void> {
  if (saveTimer) {
    clearTimeout(saveTimer)
    saveTimer = null
  }
  const item = current.value
  if (!item || item.submitted) return
  if (item.draft === currentAnswer.value) return
  saving.value = true
  try {
    await sentenceApi.saveDraft(sessionId, item.session_item_id, currentAnswer.value)
    item.draft = currentAnswer.value
    savedHint.value = true
    setTimeout(() => (savedHint.value = false), 1500)
  } catch {
    // 草稿保存失败不打断答题
  } finally {
    saving.value = false
  }
}

async function submit(selfRating: SentenceSelfRating): Promise<void> {
  const item = current.value
  if (!item || item.submitted || submitting.value) return
  submitting.value = true
  try {
    const res = await sentenceApi.submit(
      sessionId,
      item.session_item_id,
      currentAnswer.value,
      selfRating,
    )
    item.submitted = true
    item.self_rating = res.data?.self_rating ?? selfRating
    item.draft = currentAnswer.value
    // 提交后重新拉会话，拿到参考译文
    const refreshed = await sentenceApi.session(sessionId)
    session.value = refreshed.data

    const nextPending = items.value.findIndex((i) => !i.submitted)
    if (nextPending >= 0) {
      currentIndex.value = nextPending
      currentAnswer.value = items.value[nextPending].draft ?? ''
    } else {
      currentAnswer.value = item.draft
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '提交失败'
  } finally {
    submitting.value = false
  }
}

function finish(): void {
  void router.push({ path: '/sentence/result', query: { id: String(sessionId) } })
}

watch(
  currentAnswer,
  () => {
    const item = current.value
    if (item && !item.submitted) scheduleSave()
  },
)

onMounted(load)
onBeforeUnmount(() => {
  void flushDraft()
  if (saveTimer) clearTimeout(saveTimer)
})
</script>

<template>
  <div class="mx-auto flex w-full max-w-3xl flex-col gap-4 sm:gap-5">
    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="练习加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <template v-else-if="session && current">
      <header class="flex items-center justify-between">
        <div>
          <h1 class="m-0 text-h1 font-semibold text-title">句子翻译练习</h1>
          <p class="mt-1 mb-0 text-[13px] text-muted">
            {{ isEnToZh ? '英译中' : '中译英' }} · 进度 {{ currentIndex + 1 }}/{{ session.total }}
          </p>
        </div>
        <el-button text @click="finish">查看结果</el-button>
      </header>

      <!-- 进度条 -->
      <div class="flex gap-1.5">
        <span
          v-for="it in items"
          :key="it.session_item_id"
          class="h-1.5 flex-1 rounded-full"
          :class="
            it.submitted
              ? 'bg-primary'
              : items.indexOf(it) === currentIndex
                ? 'bg-primary-light'
                : 'bg-brand-100'
          "
        />
      </div>

      <!-- 题目卡片 -->
      <section class="flex flex-col gap-4 rounded-card border border-line bg-surface p-5 shadow-card sm:p-6">
        <div class="flex items-start justify-between gap-3">
          <p class="m-0 whitespace-pre-wrap text-body leading-relaxed text-title">
            {{ current.prompt }}
          </p>
          <span class="shrink-0 rounded-pill bg-brand-50 px-2 py-0.5 text-[11px] text-muted">
            {{ isEnToZh ? '译成中文' : '译成英文' }}
          </span>
        </div>

        <!-- 重点词汇提示 -->
        <div v-if="current.vocab_hints.length" class="rounded-control bg-primary-pale p-3.5">
          <p class="m-0 mb-2 text-caption font-medium text-primary">本句重点词汇</p>
          <div class="flex flex-wrap gap-2">
            <el-tooltip
              v-for="hint in current.vocab_hints"
              :key="hint.item_id"
              :content="`${hint.meaning}${hint.part_of_speech ? '（' + hint.part_of_speech + '）' : ''}`"
              placement="top"
            >
              <button
                class="rounded-pill border border-line bg-surface px-2.5 py-1 text-caption text-body transition-colors hover:border-primary hover:text-primary"
                @click="router.push({ path: `/vocabulary/${hint.item_id}` })"
              >
                {{ hint.text }}
              </button>
            </el-tooltip>
          </div>
          <p class="mt-2 mb-0 text-[11px] text-muted">点击词汇可查看释义，提交后展示参考译文</p>
        </div>

        <!-- 输入区 -->
        <div>
          <label class="mb-1.5 block text-caption font-medium text-body">你的译文</label>
          <el-input
            v-model="currentAnswer"
            type="textarea"
            :rows="4"
            :disabled="current.submitted"
            :placeholder="isEnToZh ? '请输入中文译文…' : '请输入英文译文…'"
            @blur="flushDraft"
          />
          <p class="mt-1.5 mb-0 flex items-center gap-2 text-[11px] text-muted">
            <span v-if="saving">保存中…</span>
            <span v-else-if="savedHint" class="text-primary">已自动保存草稿</span>
            <span v-else>切换题目时自动保存草稿</span>
          </p>
        </div>

        <!-- 提交后展示参考译文 -->
        <div v-if="current.submitted" class="rounded-control border border-line bg-brand-50 p-4">
          <p class="m-0 mb-1.5 text-caption font-medium text-title">参考译文（人工审核）</p>
          <p class="m-0 whitespace-pre-wrap text-body leading-relaxed text-title">
            {{ current.reference_translation }}
          </p>
          <p v-if="current.self_rating" class="mt-2 mb-0 text-caption text-muted">
            你的自评：
            {{ selfRatings.find((r) => r.code === current.self_rating)?.label }}
          </p>
        </div>

        <!-- 自评 + 提交 -->
        <div v-if="!current.submitted">
          <label class="mb-2 block text-caption font-medium text-body">提交并自评</label>
          <div class="grid grid-cols-1 gap-2 sm:grid-cols-3">
            <button
              v-for="r in selfRatings"
              :key="r.code"
              class="flex flex-col items-start gap-0.5 rounded-control border p-3 text-left transition-colors hover:border-primary"
              :disabled="submitting"
              @click="submit(r.code)"
            >
              <span class="text-body font-medium text-title">{{ r.label }}</span>
              <span class="text-[11px] text-muted">{{ r.desc }}</span>
            </button>
          </div>
        </div>
      </section>

      <!-- 导航 -->
      <footer class="flex items-center justify-between gap-3">
        <el-button :disabled="currentIndex === 0" @click="goTo(currentIndex - 1)">
          上一题
        </el-button>
        <span class="text-caption text-muted">已提交 {{ answeredCount }}/{{ session.total }}</span>
        <el-button
          v-if="currentIndex < items.length - 1"
          type="primary"
          @click="goTo(currentIndex + 1)"
        >
          下一题
        </el-button>
        <el-button v-else type="primary" @click="finish">完成练习</el-button>
      </footer>
    </template>
  </div>
</template>
