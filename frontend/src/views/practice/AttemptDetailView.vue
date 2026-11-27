<script setup lang="ts">
import {
  ArrowLeft,
  EditPen,
} from '@element-plus/icons-vue'
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'

import { practiceApi } from '@/api/modules/practice'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import QuestionBadges from '@/components/practice/QuestionBadges.vue'
import type { AttemptDetail } from '@/types/practice'
import { formatDateTime } from '@/utils/datetime'
import { questionDetailPath } from '@/utils/questionLink'
import { normalizeChinese, normalizeEnglish } from '@/utils/text'

const route = useRoute()

const detail = ref<AttemptDetail | null>(null)
const loading = ref(true)
const errorMessage = ref('')

const isSubmitted = computed(() => detail.value?.attempt.status === 'submitted')
const chineseBody = computed(() => normalizeChinese(detail.value?.chinese_text))
const referenceBody = computed(() =>
  normalizeEnglish(detail.value?.reference_translation),
)

const wordCount = computed(() => {
  const text = detail.value?.attempt.answer_text.trim() ?? ''
  return text ? text.split(/\s+/).length : 0
})

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await practiceApi.attempt(Number(route.params.id))
    if (!response.data) throw new Error('记录不存在')
    detail.value = response.data
  } catch (error) {
    detail.value = null
    errorMessage.value = error instanceof Error ? error.message : '加载练习记录失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="flex flex-col gap-4">
    <RouterLink
      to="/practice/attempts"
      class="inline-flex w-fit items-center gap-1 text-caption text-muted no-underline transition-colors hover:text-primary"
    >
      <el-icon :size="13"><ArrowLeft /></el-icon>
      返回练习记录
    </RouterLink>

    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="练习记录加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <div
      v-else-if="detail"
      class="grid gap-4 xl:grid-cols-[minmax(0,1fr)_320px] xl:items-start"
    >
      <div class="flex min-w-0 flex-col gap-4">
        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-6"
          aria-label="记录概要"
        >
          <div class="flex flex-wrap items-start justify-between gap-2">
            <h1 class="m-0 text-h1 font-semibold leading-snug text-title">
              {{ detail.question.title }}
            </h1>
            <span
              class="shrink-0 rounded-pill px-2.5 py-1 text-[11px]"
              :class="
                isSubmitted
                  ? 'bg-success-soft text-success'
                  : 'bg-warning-soft text-warning'
              "
            >
              {{ detail.attempt.status_label }}
            </span>
          </div>

          <div class="mt-3">
            <QuestionBadges
              :exam-type-label="detail.question.exam_type_label"
              :source-type="detail.question.source_type"
              :source-type-label="detail.question.source_type_label"
              :exam-year="detail.question.exam_year"
              :exam-session="detail.question.exam_session"
              :topic-label="detail.question.topic_label"
              :difficulty="detail.question.difficulty"
              :difficulty-label="detail.question.difficulty_label"
              :char-count="detail.question.char_count"
            />
          </div>

          <p class="mt-3 mb-0 text-[11px] text-muted">
            记录 #{{ detail.attempt.id }} ·
            开始于 {{ formatDateTime(detail.attempt.started_at) }} ·
            <template v-if="detail.attempt.submitted_at">
              提交于 {{ formatDateTime(detail.attempt.submitted_at) }}
            </template>
            <template v-else>尚未提交（草稿）</template>
          </p>
        </section>

        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-6"
          aria-label="题目原文"
        >
          <h2 class="m-0 text-h3 font-semibold text-title">题目原文</h2>
          <div
            class="mt-3 rounded-control border border-line bg-brand-50/50 p-4 text-[15px] leading-[1.9] text-title"
          >
            <p class="m-0">{{ chineseBody }}</p>
          </div>
        </section>

        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-6"
          aria-label="我的译文"
        >
          <div class="flex flex-wrap items-center justify-between gap-2">
            <h2 class="m-0 text-h3 font-semibold text-title">我的译文</h2>
            <span class="rounded-pill bg-brand-50 px-2.5 py-1 text-[11px] text-muted">
              {{ wordCount }} 词
            </span>
          </div>

          <p
            v-if="!detail.attempt.answer_text.trim()"
            class="mt-3 mb-0 rounded-control border border-dashed border-line-strong bg-brand-50/60 px-3 py-4 text-[12px] text-muted"
          >
            这条记录还没有内容。
            <RouterLink
              :to="questionDetailPath(detail.question.slug, detail.question.authorization_status)"
              class="text-primary no-underline hover:underline"
            >
              去继续作答
            </RouterLink>
          </p>

          <p
            v-else
            class="mt-3 mb-0 whitespace-pre-line break-words text-[14px] leading-[1.9] text-body"
          >
            {{ detail.attempt.answer_text }}
          </p>
        </section>

        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-6"
          aria-label="参考译文"
        >
          <h2 class="m-0 text-h3 font-semibold text-title">参考译文</h2>

          <template v-if="!isSubmitted">
            <p
              class="mt-3 mb-0 rounded-control border border-dashed border-line-strong bg-brand-50/60 px-3 py-3 text-[12px] text-muted"
            >
              提交后可以查看参考译文。
            </p>
          </template>
          <template v-else-if="detail.reference_available && detail.reference_translation">
            <p class="mt-3 mb-0 text-[14px] leading-[1.9] text-body">
              {{ referenceBody }}
            </p>
            <p class="mt-3 mb-0 text-[11px] text-muted">
              译文不唯一，这里只是其中一种合理译法。
            </p>
          </template>
          <p
            v-else
            class="mt-3 mb-0 rounded-control border border-dashed border-line-strong bg-brand-50/60 px-3 py-3 text-[12px] leading-relaxed text-muted"
          >
            {{ detail.reference_notice ?? '该题暂未提供参考译文。' }}
          </p>
        </section>
      </div>

      <aside class="flex min-w-0 flex-col gap-4">
        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card"
          aria-label="题目来源"
        >
          <h2 class="m-0 text-h3 font-semibold text-title">题目来源</h2>
          <p class="mt-2 mb-0 text-[12px] leading-relaxed text-body">
            {{ detail.source_description }}
          </p>
          <p class="mt-2 mb-0 text-[11px] text-muted">
            {{ detail.question.source_name }} ·
            {{ detail.question.verification_label }} ·
            {{ detail.question.authorization_label }}
          </p>
        </section>

        <section
          class="rounded-card border border-line bg-surface p-4 shadow-card"
          aria-label="后续操作"
        >
          <h2 class="m-0 text-h3 font-semibold text-title">
            {{ isSubmitted ? '再练一次' : '继续作答' }}
          </h2>
          <p class="mt-1.5 mb-3 text-[12px] leading-relaxed text-muted">
            {{
              isSubmitted
                ? '重新练习会新建一条记录，当前这条提交会完整保留。'
                : '草稿可以继续编辑，提交后会生成一条独立记录。'
            }}
          </p>
          <RouterLink
            :to="questionDetailPath(detail.question.slug, detail.question.authorization_status)"
            class="no-underline"
          >
            <el-button type="primary" class="w-full">
              <el-icon class="mr-1"><EditPen /></el-icon>
              {{ isSubmitted ? '去重新练习' : '回到题目继续写' }}
            </el-button>
          </RouterLink>
        </section>
      </aside>
    </div>
  </div>
</template>
