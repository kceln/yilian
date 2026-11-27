<script setup lang="ts">
import { computed, ref, watch } from 'vue'

import AppHeader from '@/components/AppHeader.vue'
import AppSidebar from '@/components/AppSidebar.vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const drawerOpen = ref(false)

const pageTitle = computed(() => (route.meta.title as string) ?? '译练 CET')
const pageBreadcrumb = computed(() => (route.meta.breadcrumb as string) ?? '首页')

// 切换页面时关闭移动端抽屉
watch(
  () => route.path,
  () => {
    drawerOpen.value = false
  },
)
</script>

<template>
  <div class="flex h-dvh overflow-hidden bg-page">
    <!-- 桌面 / 平板：固定侧边栏（平板自动收窄为图标栏） -->
    <div class="hidden shrink-0 md:block">
      <AppSidebar />
    </div>

    <!-- 手机：抽屉式导航 -->
    <el-drawer
      v-model="drawerOpen"
      direction="ltr"
      size="248px"
      :with-header="false"
      class="sidebar-drawer"
    >
      <AppSidebar in-drawer />
    </el-drawer>

    <!-- 右侧主区域 -->
    <div class="flex min-w-0 flex-1 flex-col">
      <AppHeader
        :title="pageTitle"
        :breadcrumb="pageBreadcrumb"
        @toggle-sidebar="drawerOpen = true"
      />

      <main class="flex-1 overflow-y-auto">
        <div
          class="mx-auto w-full max-w-[1280px] px-4 py-5 sm:px-6 sm:py-6 lg:px-8 lg:py-7"
        >
          <RouterView />
        </div>
      </main>
    </div>
  </div>
</template>

<style scoped>
/* 抽屉内部不留默认内边距，让侧边栏自行控制 */
:deep(.sidebar-drawer .el-drawer__body) {
  padding: 0;
}
</style>
