<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { drillApi } from '@/api/modules/drill'
import type { DrillMode } from '@/types/drill'

const router = useRouter()
const route = useRoute()

const mode = ref<DrillMode>('mixed')
const examType = ref('')
const topic = ref('')
const itemType = ref('')
const special = ref<'wrong' | 'due' | ''>((route.query.special as 'wrong' | 'due') || '')
const count = ref(20)

const loading = ref(false)
const errorMessage = ref('')

const modes: Array<{ code: DrillMode; label: string; desc: string }> = [
  { code: 'mixed', label: '混合练习', desc: '随机组合以下全部题型' },
  { code: 'en_to_zh', label: '英译中', desc: '看到英文，选出正确中文释义' },
  { code: 'zh_to_en', label: '中译英', desc: '看到中文释义，选出正确英文' },
  { code: 'meaning_choice', label: '词义辨析', desc: '从相近释义中选出最准确的一项' },
  { code: 'collocation', label: '词组搭配', desc: '选择正确的英文词组搭配' },
]

const examTypes = [
  { code: '', label: '全部词汇' },
  { code: 'cet4', label: '四级词汇' },
  { code: 'cet6', label: '六级词汇' },
]

const itemTypes = [
  { code: '', label: '单词与词组' },
  { code: 'word', label: '只练单词' },
  { code: 'phrase', label: '只练词组' },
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

async function start(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const scope: Record<string, string> = {}
    if (examType.value) scope.exam_type = examType.value
    if (topic.value) scope.topic = topic.value
    if (itemType.value) scope.item_type = itemType.value

    const response = await drillApi.start({
      mode: mode.value,
      scope: Object.keys(scope).length ? scope : undefined,
      special: special.value || undefined,
      count: count.value,
    })
    const sessionId = response.data?.session_id
    if (sessionId) {
      void router.push({ path: '/drill/session', query: { id: String(sessionId) } })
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
      <h1 class="m-0 text-h1 font-semibold text-title">词汇专项练习</h1>
      <p class="mt-1.5 mb-0 text-[13px] text-muted">
        选择题自动判分，答错的词会自动进入错词本，并按间隔复习安排复习时间。
      </p>
    </header>

    <section class="flex flex-col gap-5 rounded-card border border-line bg-surface p-5 shadow-card sm:p-6">
      <!-- 练习模式 -->
      <div>
        <label class="mb-2 block text-caption font-medium text-body">练习模式</label>
        <div class="grid grid-cols-1 gap-2 sm:grid-cols-2">
          <button
            v-for="m in modes"
            :key="m.code"
            class="flex flex-col items-start gap-0.5 rounded-control border p-3 text-left transition-colors"
            :class="
              mode === m.code
                ? 'border-primary bg-primary-light'
                : 'border-line bg-surface hover:border-line-strong'
            "
            @click="mode = m.code"
          >
            <span
              class="text-body font-medium"
              :class="mode === m.code ? 'text-primary' : 'text-title'"
            >
              {{ m.label }}
            </span>
            <span class="text-caption text-muted">{{ m.desc }}</span>
          </button>
        </div>
      </div>

      <!-- 练习范围 -->
      <div>
        <label class="mb-2 block text-caption font-medium text-body">练习范围</label>
        <div class="grid grid-cols-1 gap-3 sm:grid-cols-3">
          <div>
            <span class="mb-1.5 block text-[11px] text-muted">考试级别</span>
            <el-select v-model="examType" class="w-full" :disabled="Boolean(special)">
              <el-option
                v-for="e in examTypes"
                :key="e.code"
                :label="e.label"
                :value="e.code"
              />
            </el-select>
          </div>
          <div>
            <span class="mb-1.5 block text-[11px] text-muted">词汇类型</span>
            <el-select v-model="itemType" class="w-full" :disabled="Boolean(special)">
              <el-option
                v-for="t in itemTypes"
                :key="t.code"
                :label="t.label"
                :value="t.code"
              />
            </el-select>
          </div>
          <div>
            <span class="mb-1.5 block text-[11px] text-muted">主题</span>
            <el-select v-model="topic" class="w-full" :disabled="Boolean(special)">
              <el-option
                v-for="t in topics"
                :key="t.code"
                :label="t.label"
                :value="t.code"
              />
            </el-select>
          </div>
        </div>
      </div>

      <!-- 专项 -->
      <div>
        <label class="mb-2 block text-caption font-medium text-body">专项练习</label>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="s in [
              { code: '', label: '常规练习' },
              { code: 'wrong', label: '错词专项' },
              { code: 'due', label: '到期复习专项' },
            ]"
            :key="s.code"
            class="rounded-pill border px-3.5 py-1.5 text-body transition-colors"
            :class="
              special === s.code
                ? 'border-primary bg-primary-light text-primary'
                : 'border-line bg-surface text-body hover:border-line-strong'
            "
            @click="special = s.code as 'wrong' | 'due' | ''"
          >
            {{ s.label }}
          </button>
        </div>
        <p v-if="special" class="mt-2 mb-0 text-caption text-muted">
          {{
            special === 'wrong'
              ? '只练习错词本里的词（范围筛选自动失效）'
              : '只练习已到期的复习词（范围筛选自动失效）'
          }}
        </p>
      </div>

      <!-- 题量 -->
      <div>
        <label class="mb-1.5 block text-caption font-medium text-body">
          题量：{{ count }} 题
        </label>
        <el-slider v-model="count" :min="5" :max="50" :step="5" />
      </div>

      <el-button type="primary" size="large" :loading="loading" class="w-full" @click="start">
        开始练习
      </el-button>

      <p v-if="errorMessage" class="m-0 text-caption text-danger">{{ errorMessage }}</p>
    </section>
  </div>
</template>
