<script setup lang="ts">
import { Close, Search } from '@element-plus/icons-vue'
import { computed, onBeforeUnmount, ref, watch } from 'vue'

import type { PracticeTaxonomy, QuestionFilterState } from '@/types/practice'

/**
 * 题目筛选栏。
 *
 * 与学习中心的筛选保持同一套视觉（胶囊按钮 + 浅绿底色），
 * 但多了一组「来源」和「年份」：来源是这一阶段最关键的筛选维度，
 * 年份下拉只在库里存在已核验真题时出现。
 */
const props = defineProps<{
  filters: QuestionFilterState
  taxonomy: PracticeTaxonomy
}>()

const emit = defineEmits<{
  (e: 'change', patch: Partial<QuestionFilterState>): void
  (e: 'reset'): void
}>()

const input = ref(props.filters.keyword)
let timer: number | undefined

watch(
  () => props.filters.keyword,
  (value) => {
    if (value !== input.value) input.value = value
  },
)

function commitKeyword(value: string): void {
  window.clearTimeout(timer)
  const next = value.trim()
  if (next !== props.filters.keyword) emit('change', { keyword: next })
}

function handleInput(value: string): void {
  input.value = value
  window.clearTimeout(timer)
  timer = window.setTimeout(() => commitKeyword(value), 350)
}

function handleClearKeyword(): void {
  input.value = ''
  commitKeyword('')
}

onBeforeUnmount(() => window.clearTimeout(timer))

const hasActive = computed(
  () =>
    Boolean(props.filters.keyword) ||
    Boolean(props.filters.examType) ||
    Boolean(props.filters.sourceType) ||
    Boolean(props.filters.examYear) ||
    Boolean(props.filters.topic) ||
    Boolean(props.filters.difficulty),
)

/** 空串表示「全部」，统一走同一个 chip 逻辑 */
function chipClass(active: boolean): string {
  return active
    ? 'bg-primary font-medium text-white'
    : 'bg-brand-50 text-body hover:bg-brand-100 hover:text-primary'
}
</script>

<template>
  <section
    class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-5"
    aria-label="题目筛选"
  >
    <!-- 搜索 + 下拉 -->
    <div class="flex flex-col gap-2.5 sm:flex-row sm:flex-wrap sm:items-center">
      <el-input
        :model-value="input"
        class="sm:max-w-xs"
        placeholder="搜索题目名称或原文"
        clearable
        :prefix-icon="Search"
        aria-label="搜索题目"
        @update:model-value="handleInput"
        @keyup.enter="commitKeyword(input)"
        @clear="handleClearKeyword"
      />

      <div class="w-full sm:w-40">
        <el-select
          :model-value="filters.topic"
          placeholder="全部主题"
          clearable
          aria-label="按主题筛选"
          @update:model-value="(value: string | undefined) => emit('change', { topic: value ?? '' })"
        >
          <el-option
            v-for="item in taxonomy.topics"
            :key="item.code"
            :label="item.label"
            :value="item.code"
          />
        </el-select>
      </div>

      <div v-if="taxonomy.years.length > 0" class="w-full sm:w-36">
        <el-select
          :model-value="filters.examYear"
          placeholder="全部年份"
          clearable
          aria-label="按年份筛选"
          @update:model-value="(value: string | undefined) => emit('change', { examYear: value ?? '' })"
        >
          <el-option
            v-for="year in taxonomy.years"
            :key="year"
            :label="`${year} 年`"
            :value="String(year)"
          />
        </el-select>
      </div>

      <el-button v-if="hasActive" class="sm:ml-auto" text @click="emit('reset')">
        <el-icon class="mr-1"><Close /></el-icon>
        清除筛选
      </el-button>
    </div>

    <!-- 考试类型 -->
    <div class="mt-4 flex flex-col gap-2 border-t border-line pt-4">
      <span class="text-caption font-medium text-muted">考试类型</span>
      <div class="flex flex-wrap gap-2">
        <button
          type="button"
          class="rounded-pill px-3 py-1.5 text-caption transition-colors"
          :class="chipClass(filters.examType === '')"
          @click="emit('change', { examType: '' })"
        >
          全部
        </button>
        <button
          v-for="item in taxonomy.exam_types"
          :key="item.code"
          type="button"
          class="rounded-pill px-3 py-1.5 text-caption transition-colors"
          :class="chipClass(filters.examType === item.code)"
          @click="emit('change', { examType: item.code })"
        >
          {{ item.label }}
        </button>
      </div>
    </div>

    <!-- 来源 -->
    <div class="mt-3 flex flex-col gap-2">
      <span class="text-caption font-medium text-muted">题目来源</span>
      <div class="flex flex-wrap gap-2">
        <button
          type="button"
          class="rounded-pill px-3 py-1.5 text-caption transition-colors"
          :class="chipClass(filters.sourceType === '')"
          @click="emit('change', { sourceType: '' })"
        >
          全部
        </button>
        <button
          v-for="item in taxonomy.source_types"
          :key="item.code"
          type="button"
          class="rounded-pill px-3 py-1.5 text-caption transition-colors"
          :class="chipClass(filters.sourceType === item.code)"
          @click="emit('change', { sourceType: item.code })"
        >
          {{ item.label }}
          <span
            class="ml-1 text-[10px] opacity-70"
            :class="filters.sourceType === item.code ? 'text-white' : 'text-muted'"
          >
            {{ item.count }}
          </span>
        </button>
      </div>
    </div>

    <!-- 难度 -->
    <div class="mt-3 flex flex-col gap-2">
      <span class="text-caption font-medium text-muted">难度</span>
      <div class="flex flex-wrap gap-2">
        <button
          type="button"
          class="rounded-pill px-3 py-1.5 text-caption transition-colors"
          :class="chipClass(filters.difficulty === '')"
          @click="emit('change', { difficulty: '' })"
        >
          全部
        </button>
        <button
          v-for="item in taxonomy.difficulties"
          :key="item.code"
          type="button"
          class="rounded-pill px-3 py-1.5 text-caption transition-colors"
          :class="chipClass(filters.difficulty === item.code)"
          @click="emit('change', { difficulty: item.code })"
        >
          {{ item.label }}
        </button>
      </div>
    </div>
  </section>
</template>
