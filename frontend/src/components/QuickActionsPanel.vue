<script setup lang="ts">
import { Collection, Document, EditPen } from '@element-plus/icons-vue'
import type { Component } from 'vue'

import DashboardPanel from '@/components/DashboardPanel.vue'
import type { QuickActionItem } from '@/types/dashboard'

defineProps<{ actions: QuickActionItem[] }>()

const iconMap: Record<string, Component> = {
  edit: EditPen,
  document: Document,
  collection: Collection,
}
</script>

<template>
  <DashboardPanel title="快捷入口" desc="功能正在开发中，暂不可用">
    <div class="grid grid-cols-2 gap-3 lg:grid-cols-4">
      <div
        v-for="action in actions"
        :key="action.key"
        class="cursor-not-allowed rounded-control border border-line bg-surface p-3.5 sm:p-4"
        :title="`${action.title}（即将开放）`"
        aria-disabled="true"
      >
        <div class="flex items-start justify-between gap-2">
          <div
            class="grid h-9 w-9 shrink-0 place-items-center rounded-[10px] bg-primary-light text-primary"
          >
            <el-icon :size="17">
              <component :is="iconMap[action.icon]" />
            </el-icon>
          </div>
          <span
            class="shrink-0 rounded-pill bg-brand-50 px-1.5 py-0.5 text-[10px] leading-none text-muted"
          >
            即将开放
          </span>
        </div>

        <p class="mt-3 mb-0 truncate text-body font-medium text-title">
          {{ action.title }}
        </p>
        <p class="mt-0.5 mb-0 line-clamp-2 text-[11px] leading-relaxed text-muted">
          {{ action.desc }}
        </p>
      </div>
    </div>
  </DashboardPanel>
</template>
