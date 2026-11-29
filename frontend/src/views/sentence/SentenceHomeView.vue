<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import { sentenceApi } from '@/api/modules/sentence'
import type { SentenceDirection } from '@/types/sentence'

const router = useRouter()

const direction = ref<SentenceDirection>('zh_to_en')
const examType = ref('')
const topic = ref('')
const sourceType = ref('')
const mode = ref('random')
const count = ref(10)

const loading = ref(false)
const errorMessage = ref('')

const directions: Array<{ code: SentenceDirection; label: string; desc: string }> = [
  { code: 'zh_to_en', label: '中译英', desc: '看到中文原句，翻译成英文' },
  { code: 'en_to_zh', label: '英译中', desc: '看到英文原句，翻译成中文' },
]

const examTypes = [
  { code: '', label: '全部' },
  { code: 'cet4', label: '四级' },
  { code: 'cet6', label: '六级' },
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

const sourceTypes = [
  { code: '', label: '不限来源' },
  { code: 'original', label: '平台原创练习素材' },
  { code: 'textbook', label: '教材配套素材' },
  { code: 'past_exam', label: '历年真题' },
]

async function start(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await sentenceApi.start({
      direction: direction.value,
      exam_type: examType.value || undefined,
      topic: topic.value || undefined,
      source_type: sourceType.value || undefined,
      mode: mode.value,
      count: count.value,
    })
    const sessionId = response.data?.session_id
    if (sessionId) {
      void router.push({ path: '/sentence/session', query: { id: String(sessionId) } })
    } else {
      errorMessage.value = '创建练习失败，请重试'
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '创建练习失败'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="mx-auto flex w-full max-w-2xl flex-col gap-4 sm:gap-5">
    <header>
      <h1 class="m-0 text-h1 font-semibold text-title">句子翻译练习</h1>
      <p class="mt-1.5 mb-0 text-[13px] text-muted">
        逐句翻译，把已学词汇用到句子里。提交后可对照人工审核的参考译文并自评。
      </p>
    </header>

    <section class="flex flex-col gap-5 rounded-card border border-line bg-surface p-5 shadow-card sm:p-6">
      <!-- 翻译方向 -->
      <div>
        <label class="mb-2 block text-caption font-medium text-body">翻译方向</label>
        <div class="grid grid-cols-1 gap-2 sm:grid-cols-2">
          <button
            v-for="d in directions"
            :key="d.code"
            class="flex flex-col items-start gap-0.5 rounded-control border p-3 text-left transition-colors"
            :class="
              direction === d.code
                ? 'border-primary bg-primary-light'
                : 'border-line bg-surface hover:border-line-strong'
            "
            @click="direction = d.code"
          >
            <span
              class="text-body font-medium"
              :class="direction === d.code ? 'text-primary' : 'text-title'"
            >
              {{ d.label }}
            </span>
            <span class="text-caption text-muted">{{ d.desc }}</span>
          </button>
        </div>
      </div>

      <!-- 筛选 -->
      <div>
        <label class="mb-2 block text-caption font-medium text-body">练习范围</label>
        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div>
            <span class="mb-1.5 block text-[11px] text-muted">考试级别</span>
            <el-select v-model="examType" class="w-full">
              <el-option v-for="e in examTypes" :key="e.code" :label="e.label" :value="e.code" />
            </el-select>
          </div>
          <div>
            <span class="mb-1.5 block text-[11px] text-muted">词汇主题</span>
            <el-select v-model="topic" class="w-full">
              <el-option v-for="t in topics" :key="t.code" :label="t.label" :value="t.code" />
            </el-select>
          </div>
          <div>
            <span class="mb-1.5 block text-[11px] text-muted">文章来源</span>
            <el-select v-model="sourceType" class="w-full">
              <el-option v-for="s in sourceTypes" :key="s.code" :label="s.label" :value="s.code" />
            </el-select>
          </div>
          <div>
            <span class="mb-1.5 block text-[11px] text-muted">出题顺序</span>
            <el-select v-model="mode" class="w-full">
              <el-option label="随机练习" value="random" />
              <el-option label="顺序练习" value="sequential" />
            </el-select>
          </div>
        </div>
      </div>

      <!-- 题量 -->
      <div>
        <label class="mb-1.5 block text-caption font-medium text-body">
          题量：{{ count }} 句
        </label>
        <el-slider v-model="count" :min="1" :max="50" :step="1" />
      </div>

      <el-button type="primary" size="large" :loading="loading" class="w-full" @click="start">
        开始练习
      </el-button>

      <p v-if="errorMessage" class="m-0 text-caption text-danger">{{ errorMessage }}</p>
    </section>
  </div>
</template>
