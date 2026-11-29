<script setup lang="ts">
import type { Component } from 'vue'
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { adminApi, clearAdminCredential, getAdminCredential } from '@/api/modules/admin'
import {
  Document,
  DataAnalysis,
  Histogram,
  HomeFilled,
  Key,
  Lock,
  TakeawayBox,
} from '@element-plus/icons-vue'

interface AdminNavItem {
  key: string
  label: string
  icon: Component
  to: string
}

const router = useRouter()

const navItems: AdminNavItem[] = [
  { key: 'dashboard', label: '管理首页', icon: HomeFilled, to: '/admin' },
  { key: 'vocab', label: '词汇管理', icon: Document, to: '/admin/vocabulary' },
  { key: 'pending', label: '待审核', icon: Key, to: '/admin/vocabulary?review_status=pending' },
  { key: 'published', label: '已发布', icon: Histogram, to: '/admin/vocabulary?published_state=published' },
  { key: 'unpublished', label: '已下架', icon: TakeawayBox, to: '/admin/vocabulary?published_state=unpublished' },
  { key: 'sources', label: '来源管理', icon: DataAnalysis, to: '/admin/sources' },
  { key: 'logs', label: '审核日志', icon: Lock, to: '/admin/logs' },
]

const authed = ref(false)
const checking = ref(true)
const username = ref('')

async function checkAuth(): Promise<void> {
  checking.value = true
  try {
    const info = await adminApi.me()
    authed.value = true
    username.value = info.username
  } catch {
    authed.value = false
  } finally {
    checking.value = false
  }
}

function logout(): void {
  clearAdminCredential()
  authed.value = false
  router.push('/admin/login')
}

onMounted(() => {
  if (getAdminCredential()) {
    void checkAuth()
  } else {
    checking.value = false
    authed.value = false
  }
})
</script>

<template>
  <div class="flex h-dvh overflow-hidden bg-page">
    <!-- 侧边导航 -->
    <aside
      class="hidden w-60 shrink-0 flex-col border-r border-line bg-surface md:flex"
      aria-label="管理后台导航"
    >
      <div class="flex items-center gap-3 px-5 py-5">
        <div
          class="grid h-10 w-10 shrink-0 place-items-center rounded-[12px] bg-primary text-[15px] font-bold text-white"
        >
          管
        </div>
        <div class="min-w-0">
          <p class="m-0 truncate text-h3 font-semibold text-title">内容管理后台</p>
          <p class="m-0 truncate text-[11px] text-muted">译练 CET</p>
        </div>
      </div>

      <nav class="flex-1 overflow-y-auto px-3 py-2">
        <ul class="m-0 flex list-none flex-col gap-1 p-0">
          <li v-for="item in navItems" :key="item.key">
            <RouterLink
              :to="item.to"
              class="flex items-center gap-3 rounded-control px-3 py-2.5 text-body no-underline transition-colors hover:bg-brand-50 hover:text-primary"
              :class="
                $route.path === item.to.split('?')[0]
                  ? 'bg-primary-light font-medium text-primary'
                  : 'text-body'
              "
            >
              <el-icon :size="18" class="shrink-0"><component :is="item.icon" /></el-icon>
              <span class="truncate">{{ item.label }}</span>
            </RouterLink>
          </li>
        </ul>
      </nav>

      <div class="border-t border-line px-4 py-4">
        <p class="m-0 text-caption text-muted">
          当前账号：<span class="font-medium text-title">{{ username || '—' }}</span>
        </p>
        <el-button size="small" text type="danger" class="mt-2" @click="logout">
          退出登录
        </el-button>
      </div>
    </aside>

    <!-- 主区域 -->
    <div class="flex min-w-0 flex-1 flex-col">
      <main class="flex-1 overflow-y-auto">
        <div class="mx-auto w-full max-w-[1280px] px-4 py-6 sm:px-6 lg:px-8">
          <RouterView />
        </div>
      </main>
    </div>
  </div>
</template>
