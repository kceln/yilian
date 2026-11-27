<script setup lang="ts">
import { Close, Search } from '@element-plus/icons-vue'
import { computed, onBeforeUnmount, ref, watch } from 'vue'

import type { TaxonomyOption } from '@/types/article'

const props = defineProps<{
  keyword: string
  category: string
  level: string
  categories: TaxonomyOption[]
  levels: TaxonomyOption[]
}>()

const emit = defineEmits<{
  (e: 'search', keyword: string): void
  (e: 'select-category', code: string): void
  (e: 'select-level', code: string): void
  (e: 'reset'): void
}>()

/**
 * 输入框保留本地状态用于即时回显，对外只提交防抖后的值。
 * 外部的 keyword 变化（前进 / 后退、点击清除）会反向同步回来。
 */
const input = ref(props.keyword)
let timer: number | undefined

watch(
  () => props.keyword,
  (value) => {
    if (value !== input.value) input.value = value
  },
)

function commit(value: string): void {
  window.clearTimeout(timer)
  const next = value.trim()
  if (next !== props.keyword) emit('search', next)
}

function handleInput(value: string): void {
  input.value = value
  window.clearTimeout(timer)
  timer = window.setTimeout(() => commit(value), 350)
}

function handleEnter(): void {
  commit(input.value)
}

function handleClear(): void {
  input.value = ''
  commit('')
}

onBeforeUnmount(() => window.clearTimeout(timer))

const hasActive = computed(
  () => Boolean(props.keyword || props.category || props.level),
)
</script>

<template>
  <section
    class="rounded-card border border-line bg-surface p-4 shadow-card sm:p-5"
    aria-label="文章筛选"
  >
    <!-- 搜索 -->
    <div class="flex flex-col gap-2 sm:flex-row sm:items-center sm:gap-3">
      <el-input
        :model-value="input"
        class="sm:max-w-md"
        placeholder="搜索文章标题或简介"
        clearable
        :prefix-icon="Search"
        aria-label="搜索文章"
        @update:model-value="handleInput"
        @keyup.enter="handleEnter"
        @clear="handleClear"
      />
      <p class="m-0 text-caption text-muted">
        支持标题与简介关键词，输入后自动搜索
      </p>
      <el-button
        v-if="hasActive"
        class="sm:ml-auto"
        text
        @click="emit('reset')"
      >
        <el-icon class="mr-1"><Close /></el-icon>
        清除筛选
      </el-button>
    </div>

    <!-- 分类 -->
    <div class="mt-4 flex flex-col gap-2 border-t border-line pt-4">
      <span class="text-caption font-medium text-muted">分类</span>
      <div class="flex flex-wrap gap-2">
        <button
          type="button"
          class="rounded-pill px-3 py-1.5 text-caption transition-colors"
          :class="
            category === ''
              ? 'bg-primary font-medium text-white'
              : 'bg-brand-50 text-body hover:bg-brand-100 hover:text-primary'
          "
          @click="emit('select-category', '')"
        >
          全部
        </button>
        <button
          v-for="item in categories"
          :key="item.code"
          type="button"
          class="rounded-pill px-3 py-1.5 text-caption transition-colors"
          :class="
            category === item.code
              ? 'bg-primary font-medium text-white'
              : 'bg-brand-50 text-body hover:bg-brand-100 hover:text-primary'
          "
          @click="emit('select-category', item.code)"
        >
          {{ item.label }}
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
          :class="
            level === ''
              ? 'bg-primary font-medium text-white'
              : 'bg-brand-50 text-body hover:bg-brand-100 hover:text-primary'
          "
          @click="emit('select-level', '')"
        >
          全部
        </button>
        <button
          v-for="item in levels"
          :key="item.code"
          type="button"
          class="rounded-pill px-3 py-1.5 text-caption transition-colors"
          :class="
            level === item.code
              ? 'bg-primary font-medium text-white'
              : 'bg-brand-50 text-body hover:bg-brand-100 hover:text-primary'
          "
          @click="emit('select-level', item.code)"
        >
          {{ item.label }}
        </button>
      </div>
    </div>
  </section>
</template>
