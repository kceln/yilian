<script setup lang="ts">
import DemoBadge from '@/components/DemoBadge.vue'
import type { ContinueLearningData } from '@/types/dashboard'

defineProps<{ item: ContinueLearningData }>()
</script>

<template>
  <section
    class="flex h-full flex-col rounded-card border border-brand-200 bg-primary-pale p-5"
  >
    <div class="flex flex-wrap items-center gap-2">
      <span
        class="rounded-pill bg-surface px-2 py-0.5 text-[11px] leading-none font-medium text-primary"
      >
        {{ item.topic }}
      </span>
      <DemoBadge />
    </div>

    <h2 class="mt-3 mb-0 text-h2 leading-snug font-semibold text-title">
      {{ item.title }}
    </h2>

    <p class="mt-1.5 mb-0 line-clamp-3 text-caption leading-relaxed text-muted">
      {{ item.summary }}
    </p>

    <div class="mt-auto pt-5">
      <div class="mb-1.5 flex items-center justify-between text-[11px]">
        <span class="text-muted">学习进度</span>
        <span class="font-medium text-primary">{{ item.progress }}%</span>
      </div>
      <div class="h-1.5 w-full overflow-hidden rounded-pill bg-surface/70">
        <div
          class="h-full rounded-pill bg-primary"
          :style="{ width: `${item.progress}%` }"
        />
      </div>

      <el-button class="mt-4 w-full" disabled>继续学习</el-button>
      <p class="mt-2 mb-0 text-center text-[11px] leading-none text-muted">
        学习中心即将开放 · 上次学习 {{ item.lastStudied }}
      </p>
    </div>
  </section>
</template>
