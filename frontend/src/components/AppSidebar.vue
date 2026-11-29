<script setup lang="ts">
import type { Component } from 'vue'

import {
  Aim,
  Collection,
  DataAnalysis,
  Document,
  EditPen,
  House,
  Reading,
  School,
  Ticket,
} from '@element-plus/icons-vue'
import { RouterLink, useRoute } from 'vue-router'

interface NavItem {
  key: string
  label: string
  icon: Component
  /** 已实现的页面路由；无此字段表示功能尚未开放 */
  to?: string
}

withDefaults(defineProps<{ inDrawer?: boolean }>(), { inDrawer: false })

const navItems: NavItem[] = [
  { key: 'home', label: '首页', icon: House, to: '/' },
  { key: 'study', label: '学习中心', icon: Reading, to: '/learning' },
  { key: 'vocab', label: '词汇学习', icon: School, to: '/study' },
  { key: 'practice', label: '题库练习', icon: Document, to: '/practice' },
  { key: 'practice-sessions', label: '真题专项', icon: Ticket, to: '/practice-sessions' },
  { key: 'recite', label: '单词背诵', icon: Aim, to: '/recite' },
  { key: 'drill', label: '专项练习', icon: Collection, to: '/drill' },
  { key: 'sentence', label: '句子翻译', icon: EditPen, to: '/sentence' },
  { key: 'report', label: '学习报告', icon: DataAnalysis, to: '/report' },
]

const route = useRoute()

/** 子路由（如 /learning/:slug）也要让上级菜单保持选中 */
function isActive(item: NavItem): boolean {
  if (!item.to) return false
  if (item.to === '/') return route.path === '/'
  return route.path === item.to || route.path.startsWith(`${item.to}/`)
}
</script>

<template>
  <aside
    class="flex h-full flex-col border-r border-line bg-surface"
    :class="inDrawer ? 'w-full' : 'w-[76px] lg:w-60'"
    aria-label="主导航"
  >
    <!-- 品牌标识 -->
    <div
      class="flex items-center gap-3 px-3 py-5 lg:px-5"
      :class="inDrawer ? 'justify-start' : 'justify-center lg:justify-start'"
    >
      <div
        class="grid h-10 w-10 shrink-0 place-items-center rounded-[12px] bg-primary text-[15px] font-bold text-white"
      >
        译
      </div>
      <div
        class="min-w-0"
        :class="inDrawer ? 'block' : 'hidden lg:block'"
      >
        <p class="m-0 truncate text-h3 font-semibold text-title">译练 CET</p>
        <p class="m-0 truncate text-[11px] leading-tight text-muted">
          四六级翻译学习平台
        </p>
      </div>
    </div>

    <!-- 导航菜单 -->
    <nav class="flex-1 overflow-y-auto px-2 py-2 lg:px-3">
      <ul class="m-0 flex list-none flex-col gap-1 p-0">
        <li v-for="item in navItems" :key="item.key">
          <!-- 已开放 -->
          <RouterLink
            v-if="item.to"
            :to="item.to"
            class="flex items-center gap-3 rounded-control px-3 py-2.5 text-body no-underline transition-colors"
            :class="[
              isActive(item)
                ? 'bg-primary-light font-medium text-primary'
                : 'text-body hover:bg-brand-50 hover:text-primary',
              inDrawer ? 'justify-start' : 'justify-center lg:justify-start',
            ]"
            :title="item.label"
          >
            <el-icon :size="18" class="shrink-0">
              <component :is="item.icon" />
            </el-icon>
            <span
              class="truncate"
              :class="inDrawer ? 'inline' : 'hidden lg:inline'"
            >
              {{ item.label }}
            </span>
          </RouterLink>

          <!-- 尚未开放：禁用态，不做虚假跳转 -->
          <div
            v-else
            class="flex cursor-not-allowed items-center gap-3 rounded-control px-3 py-2.5 text-body text-disabled"
            :class="inDrawer ? 'justify-start' : 'justify-center lg:justify-start'"
            :title="`${item.label}（即将开放）`"
            aria-disabled="true"
          >
            <el-icon :size="18" class="shrink-0">
              <component :is="item.icon" />
            </el-icon>
            <span
              class="truncate"
              :class="inDrawer ? 'inline' : 'hidden lg:inline'"
            >
              {{ item.label }}
            </span>
            <span
              class="ml-auto shrink-0 rounded-pill bg-brand-50 px-1.5 py-0.5 text-[10px] leading-none text-muted"
              :class="inDrawer ? 'inline-block' : 'hidden lg:inline-block'"
            >
              即将开放
            </span>
          </div>
        </li>
      </ul>
    </nav>

    <!-- 底部提示 -->
    <div
      class="px-3 pb-5"
      :class="inDrawer ? 'block' : 'hidden lg:block'"
    >
      <div class="rounded-card bg-primary-pale p-3.5">
        <p class="m-0 flex items-center gap-1.5 text-caption font-medium text-primary">
          <el-icon :size="14"><Collection /></el-icon>
          备考小贴士
        </p>
        <p class="mt-1.5 mb-0 text-[11px] leading-relaxed text-muted">
          翻译占总分 15%，建议每天精练一段，比刷十段更有效。
        </p>
      </div>
    </div>
  </aside>
</template>
