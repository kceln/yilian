<script setup lang="ts">
import { ArrowLeft, RefreshRight } from '@element-plus/icons-vue'
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { practiceSessionApi } from '@/api/modules/practiceSession'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { PracticeResultOut } from '@/types/practiceSession'
import { normalizeChinese, normalizeEnglish } from '@/utils/text'

const route = useRoute()
const router = useRouter()

const sessionId = Number(route.query.id)
const result = ref<PracticeResultOut | null>(null)
const loading = ref(true)
const errorMessage = ref('')
const retrying = ref(false)

const selfRatingLabels: Record<string, string> = {
  mastered: '掌握',
  understood: '基本理解',
  need_review: '需要复习',
}

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await practiceSessionApi.result(sessionId)
    result.value = response.data
  } catch (error) {
    result.value = null
    errorMessage.value = error instanceof Error ? error.message : '加载结果失败'
  } finally {
    loading.value = false
  }
}

async function handleRetry(): Promise<void> {
  if (!result.value) return
  retrying.value = true
  try {
    const response = await practiceSessionApi.start({
      source_type: result.value.source_type,
      exam_type: result.value.exam_type,
      mode: 'sequential',
      question_ids: result.value.entries.map((e) => e.question_id),
    })
    if (!response.data) throw new Error('创建会话失败')
    ElMessage.success('已生成新的练习会话')
    void router.push({ path: '/practice-sessions/session', query: { id: String(response.data.session_id) } })
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '无法重新练习')
  } finally {
    retrying.value = false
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
            {{ result.source_type === 'past_exam' ? '真题专项' : '原创模拟题' }}
            {{ result.exam_type === 'cet4' ? '· 四级' : result.exam_type === 'cet6' ? '· 六级' : '' }}
            · 已提交 {{ result.answered }}/{{ result.total }}
          </p>
        </div>
        <el-button :loading="retrying" @click="handleRetry">
          <el-icon class="mr-1"><RefreshRight /></el-icon>
          重新练习
        </el-button>
      </header>

      <p
        v-if="result.answered === 0"
        class="m-0 rounded-card border border-dashed border-line-strong bg-surface px-4 py-8 text-center text-[13px] text-muted"
      >
        还没有提交任何题目。返回继续作答，或重新练习整组。
      </p>

      <div
        v-for="entry in result.entries"
        :key="entry.session_item_id"
        class="flex flex-col gap-3 rounded-card border border-line bg-surface p-5 shadow-card"
      >
        <div class="flex items-start justify-between gap-3">
          <div class="min-w-0">
            <p class="m-0 text-caption text-muted">
              第 {{ entry.position + 1 }} 题 · {{ entry.title }}
              <template v-if="entry.source_type === 'past_exam' && entry.exam_session">
                · {{ entry.exam_session }}（待核验）
              </template>
            </p>
            <p class="mt-1 mb-0 whitespace-pre-wrap text-body leading-relaxed text-title">
              {{ normalizeChinese(entry.chinese_text) }}
            </p>
          </div>
          <span
            class="shrink-0 rounded-pill px-2 py-0.5 text-[11px]"
            :class="
              entry.self_rating === 'need_review'
                ? 'bg-warning-soft text-warning'
                : entry.self_rating === 'mastered'
                  ? 'bg-success-soft text-success'
                  : 'bg-info-soft text-info'
            "
          >
            {{ selfRatingLabels[entry.self_rating ?? ''] ?? '已提交' }}
          </span>
        </div>

        <div>
          <p class="m-0 text-caption font-medium text-muted">我的译文</p>
          <p class="mt-1 mb-0 whitespace-pre-wrap text-body leading-relaxed text-body">
            {{ normalizeEnglish(entry.user_translation) }}
          </p>
        </div>

        <div>
          <p class="m-0 text-caption font-medium text-muted">参考译文</p>
          <template v-if="entry.reference_available && entry.reference_translation">
            <p class="mt-1 mb-0 whitespace-pre-wrap text-body leading-relaxed text-body">
              {{ normalizeEnglish(entry.reference_translation) }}
            </p>
          </template>
          <p
            v-else
            class="mt-1 mb-0 rounded-control bg-brand-50/60 px-3 py-2 text-[12px] text-muted"
          >
            {{ entry.reference_notice ?? '该题暂未提供参考译文。' }}
          </p>
        </div>
      </div>

      <div class="flex items-center gap-3">
        <RouterLink to="/practice-sessions" class="no-underline">
          <el-button>
            <el-icon class="mr-1"><ArrowLeft /></el-icon>
            返回真题专项练习
          </el-button>
        </RouterLink>
        <RouterLink to="/practice-sessions/history" class="no-underline">
          <el-button>查看历史记录</el-button>
        </RouterLink>
      </div>
    </template>
  </div>
</template>
