<script setup lang="ts">
import DemoBadge from '@/components/DemoBadge.vue'

defineProps<{
  /** 面板标题 */
  title: string
  /** 标题下方说明 */
  desc?: string
  /** 是否标注为演示数据 */
  demo?: boolean
}>()
</script>

<template>
  <section
    class="flex flex-col rounded-card border border-line bg-surface shadow-card"
  >
    <header class="flex items-start justify-between gap-3 px-5 pt-5 pb-3.5">
      <div class="min-w-0">
        <h2 class="m-0 flex flex-wrap items-center gap-2 text-h2 font-semibold text-title">
          {{ title }}
          <DemoBadge v-if="demo" />
        </h2>
        <p v-if="desc" class="mt-1 mb-0 text-caption text-muted">
          {{ desc }}
        </p>
      </div>
      <div class="shrink-0">
        <slot name="action" />
      </div>
    </header>

    <div class="flex-1 px-5 pb-5">
      <slot />
    </div>
  </section>
</template>
