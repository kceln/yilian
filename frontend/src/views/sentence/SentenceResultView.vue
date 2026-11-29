<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { sentenceApi } from '@/api/modules/sentence'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { SentenceResultOut } from '@/types/sentence'

const route = useRoute()
const router = useRouter()

const sessionId = Number(route.query.id)
const result = ref<SentenceResultOut | null>(null)
const loading = ref(true)
const errorMessage = ref('')

const selfRatingLabels: Record<string, string> = {
  mastered: '掌握',
  understood: '基本理解',
  need_review: '需要复习',
}

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await sentenceApi.result(sessionId)
    result.value = response.data
  } catch (error) {
    result.value = null
    errorMessage.value = error instanceof Error ? error.message : '加载结果失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="mx-auto flex w-full max-w-3xl flex-col gap-4 sm:gap-5">
    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="结果加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <template v-else-if="result">
      <header class="flex items-center justify-between">
        <div>
          <h1 class="m-0 text-h1 font-semibold text-title">练习结果</h1>
          <p class="mt-1 mb-0 text-[13px] text-muted">
            {{ result.direction === 'en_to_zh' ? '英译中' : '中译英' }} · 已提交
            {{ result.answered }}/{{ result.total }}
          </p>
        </div>
        <el-button @click="router.push('/sentence')">再来一组</el-button>
      </header>

      <div
        v-for="entry in result.entries"
        :key="entry.session_item_id"
        class="flex flex-col gap-3 rounded-card border border-line bg-surface p-5 shadow-card"
      >
        <div class="flex items-start justify-between gap-3">
          <div class="min-w-0">
            <p class="m-0 text-caption text-muted">
              第 {{ entry.position + 1 }} 句 · {{ entry.article_title }}
            </p>
            <p class="mt-1 mb-0 whitespace-pre-wrap text-body leading-relaxed text-title">
              {{
                result.direction === 'en_to_zh'
                  ? entry.english_text
                  : entry.chinese_text
              }}
            </p>
          </div>
          <span
            class="shrink-0 rounded-pill px-2 py-0.5 text-[11px]"
            :class="
              entry.self_rating === 'need_review'
                ? 'bg-danger-soft text-danger'
                : entry.self_rating === 'mastered'
                  ? 'bg-primary-pale text-primary'
                  : 'bg-brand-50 text-muted'
            "
          >
            {{ selfRatingLabels[entry.self_rating ?? ''] ?? '未自评' }}
          </span>
        </div>

        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div class="rounded-control border border-line bg-surface p-3.5">
            <p class="m-0 mb-1 text-caption font-medium text-muted">你的译文</p>
            <p class="m-0 whitespace-pre-wrap text-body leading-relaxed text-body">
              {{ entry.user_translation || '（未作答）' }}
            </p>
          </div>
          <div class="rounded-control border border-primary-light bg-primary-pale p-3.5">
            <p class="m-0 mb-1 text-caption font-medium text-primary">参考译文（人工审核）</p>
            <p class="m-0 whitespace-pre-wrap text-body leading-relaxed text-title">
              {{ entry.reference_translation }}
            </p>
          </div>
        </div>

        <!-- 重点词汇 -->
        <div v-if="entry.vocab_hints.length" class="flex flex-wrap gap-2">
          <span
            v-for="hint in entry.vocab_hints"
            :key="hint.item_id"
            class="rounded-pill border border-line bg-brand-50 px-2.5 py-1 text-caption text-body"
          >
            {{ hint.text }} — {{ hint.meaning }}
          </span>
        </div>

        <p v-if="entry.explanation" class="m-0 text-caption text-muted">
          {{ entry.explanation }}
        </p>
      </div>

      <footer class="flex items-center justify-center gap-3">
        <el-button @click="router.push('/sentence/history')">查看历史记录</el-button>
        <el-button type="primary" @click="router.push('/sentence')">再来一组</el-button>
      </footer>
    </template>
  </div>
</template>
