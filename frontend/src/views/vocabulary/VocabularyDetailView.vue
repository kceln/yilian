<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { vocabularyApi } from '@/api/modules/vocabulary'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { VocabularyDetail } from '@/types/vocabulary'

const route = useRoute()
const router = useRouter()

const detail = ref<VocabularyDetail | null>(null)
const loading = ref(true)
const errorMessage = ref('')

const itemId = computed(() => Number(route.params.id))

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await vocabularyApi.detail(itemId.value)
    detail.value = response.data
  } catch (error) {
    detail.value = null
    errorMessage.value = error instanceof Error ? error.message : '加载词汇详情失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)

/** 例句中目标词前后切片，用于加粗显示（按码点偏移，不用字符串替换） */
function splitExample(en: string, start: number, end: number) {
  return {
    before: en.slice(0, start),
    target: en.slice(start, end),
    after: en.slice(end),
  }
}
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <div class="flex items-center gap-2">
      <el-button text @click="router.back()">
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
    </div>

    <StatePlaceholder v-if="loading" kind="loading" :rows="3" />

    <StatePlaceholder
      v-else-if="errorMessage || !detail"
      kind="error"
      title="词条不存在或尚未开放"
      :description="errorMessage || '该词条可能尚未通过审核，或已下架。'"
      @retry="load"
    />

    <template v-else>
      <!-- 词头卡片 -->
      <section class="rounded-card border border-line bg-surface p-6 shadow-card">
        <div class="flex items-start justify-between gap-4">
          <div class="min-w-0">
            <div class="flex flex-wrap items-baseline gap-3">
              <h1 class="m-0 text-[2rem] font-semibold leading-tight text-title">
                {{ detail.display_text }}
              </h1>
              <span
                v-if="detail.item_type === 'word'"
                class="rounded-pill bg-primary-light px-2.5 py-1 text-caption font-medium text-primary"
              >
                {{ detail.item_type_label }}
              </span>
              <span
                v-else
                class="rounded-pill bg-warning-soft px-2.5 py-1 text-caption font-medium text-warning"
              >
                {{ detail.item_type_label }}
              </span>
            </div>

            <p
              v-if="detail.phonetic_us"
              class="mt-2 mb-0 text-body text-muted"
            >
              英 {{ detail.phonetic_br || '—' }} · 美 {{ detail.phonetic_us }}
            </p>

            <div class="mt-3 flex flex-wrap gap-1.5">
              <span
                v-for="label in detail.exam_type_labels"
                :key="label"
                class="rounded-pill bg-brand-50 px-2.5 py-1 text-caption text-muted"
              >
                {{ label }}
              </span>
              <span
                v-for="label in detail.topic_labels"
                :key="label"
                class="rounded-pill bg-primary-light px-2.5 py-1 text-caption text-primary"
              >
                {{ label }}
              </span>
            </div>
          </div>

          <div
            v-if="detail.my_state"
            class="shrink-0 rounded-card bg-brand-50 px-4 py-3 text-right"
          >
            <p class="m-0 text-caption text-muted">我的状态</p>
            <p class="mt-1 mb-0 text-body font-medium text-primary">
              {{ detail.my_state.status_label }}
            </p>
          </div>
        </div>
      </section>

      <!-- 释义 -->
      <section class="rounded-card border border-line bg-surface p-5 shadow-card">
        <h2 class="m-0 text-h2 font-semibold text-title">释义</h2>
        <ul class="mt-3 m-0 flex list-none flex-col gap-3 p-0">
          <li
            v-for="(sense, index) in detail.senses"
            :key="index"
            class="flex items-start gap-3"
          >
            <span
              v-if="sense.part_of_speech_label"
              class="mt-0.5 shrink-0 rounded-control bg-primary-light px-2 py-0.5 text-caption font-medium text-primary"
            >
              {{ sense.part_of_speech_label }}
            </span>
            <span class="text-body text-body">{{ sense.meaning_cn }}</span>
            <span
              v-if="sense.usage_note"
              class="text-caption text-muted"
            >
              {{ sense.usage_note }}
            </span>
          </li>
        </ul>
      </section>

      <!-- 例句 -->
      <section
        v-if="detail.examples.length"
        class="rounded-card border border-line bg-surface p-5 shadow-card"
      >
        <h2 class="m-0 text-h2 font-semibold text-title">例句</h2>
        <div class="mt-3 flex flex-col gap-3">
          <div
            v-for="(example, index) in detail.examples"
            :key="index"
            class="rounded-control bg-brand-50 p-3.5"
          >
            <p class="m-0 text-body leading-relaxed text-title">
              <template
                v-for="(part, key) in splitExample(
                  example.english_text,
                  example.target_start,
                  example.target_end,
                )"
                :key="key"
              >
                <strong v-if="key === 'target'" class="text-primary">{{
                  part
                }}</strong>
                <template v-else>{{ part }}</template>
              </template>
            </p>
            <p class="mt-1.5 mb-0 text-[13px] text-muted">{{ example.chinese_text }}</p>
          </div>
        </div>
      </section>

      <!-- 常见搭配 -->
      <section
        v-if="detail.collocations.length"
        class="rounded-card border border-line bg-surface p-5 shadow-card"
      >
        <h2 class="m-0 text-h2 font-semibold text-title">常见搭配</h2>
        <div class="mt-3 flex flex-wrap gap-2">
          <div
            v-for="collocation in detail.collocations"
            :key="collocation.item_id"
            class="rounded-control border border-line-strong bg-surface px-3 py-2"
          >
            <p class="m-0 text-body font-medium text-title">{{ collocation.text }}</p>
            <p class="mt-0.5 mb-0 text-caption text-muted">
              {{ collocation.meaning_cn }}
            </p>
          </div>
        </div>
      </section>

      <!-- 来源 -->
      <section
        v-if="detail.source_name"
        class="rounded-card border border-line bg-surface p-5 shadow-card"
      >
        <h2 class="m-0 text-h2 font-semibold text-title">来源</h2>
        <p class="mt-2 mb-0 text-body text-body">{{ detail.source_name }}</p>
        <p
          v-if="detail.source_description"
          class="mt-1 mb-0 text-[13px] text-muted"
        >
          {{ detail.source_description }}
        </p>
      </section>
    </template>
  </div>
</template>
