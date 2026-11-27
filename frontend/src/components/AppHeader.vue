<script setup lang="ts">
import { Menu, Setting, UserFilled } from '@element-plus/icons-vue'

defineProps<{
  /** 页面标题 */
  title: string
  /** 面包屑上级 */
  breadcrumb: string
}>()

const emit = defineEmits<{
  (e: 'toggle-sidebar'): void
}>()

function handleSetting(): void {
  ElMessage.info('设置功能即将开放')
}
</script>

<template>
  <header
    class="sticky top-0 z-10 border-b border-line bg-surface/95 backdrop-blur"
  >
    <div class="flex h-16 items-center justify-between gap-3 px-4 sm:px-6">
      <!-- 左侧：菜单按钮 + 面包屑 -->
      <div class="flex min-w-0 items-center gap-3">
        <button
          type="button"
          class="grid h-9 w-9 shrink-0 place-items-center rounded-control border border-line text-body transition-colors hover:bg-brand-50 hover:text-primary md:hidden"
          aria-label="打开导航菜单"
          @click="emit('toggle-sidebar')"
        >
          <el-icon :size="18"><Menu /></el-icon>
        </button>

        <div class="min-w-0">
          <p class="m-0 truncate text-caption text-muted">
            {{ breadcrumb }}
          </p>
          <h1 class="m-0 truncate text-h3 font-semibold text-title">
            {{ title }}
          </h1>
        </div>
      </div>

      <!-- 右侧：欢迎语 + 设置 + 头像 -->
      <div class="flex shrink-0 items-center gap-2 sm:gap-3">
        <span class="hidden text-caption text-muted sm:inline">
          今天也要继续加油
        </span>

        <el-tooltip content="设置（即将开放）" placement="bottom">
          <button
            type="button"
            class="grid h-9 w-9 place-items-center rounded-control text-muted transition-colors hover:bg-brand-50 hover:text-primary"
            aria-label="设置"
            @click="handleSetting"
          >
            <el-icon :size="18"><Setting /></el-icon>
          </button>
        </el-tooltip>

        <!-- 用户头像占位：未接入账户系统 -->
        <div
          class="grid h-9 w-9 place-items-center rounded-full bg-primary-light text-primary"
          title="访客用户（演示）"
        >
          <el-icon :size="17"><UserFilled /></el-icon>
        </div>
      </div>
    </div>
  </header>
</template>
