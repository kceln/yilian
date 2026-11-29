<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import {
  adminApi,
  clearAdminCredential,
  saveAdminCredential,
} from '@/api/modules/admin'

const router = useRouter()

const username = ref('')
const password = ref('')
const loading = ref(false)
const errorMessage = ref('')

async function login(): Promise<void> {
  if (!username.value.trim() || !password.value) {
    errorMessage.value = '请输入用户名和密码'
    return
  }
  loading.value = true
  errorMessage.value = ''
  try {
    // 先保存凭据，再调用 /me 校验
    saveAdminCredential({ username: username.value.trim(), password: password.value })
    const info = await adminApi.me()
    void info
    router.push('/admin')
  } catch (error) {
    clearAdminCredential()
    errorMessage.value = error instanceof Error ? error.message : '登录失败，请检查用户名和密码'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="flex min-h-dvh items-center justify-center bg-page px-4">
    <div class="w-full max-w-sm rounded-card border border-line bg-surface p-8 shadow-card">
      <div class="mb-6 text-center">
        <div
          class="mx-auto grid h-12 w-12 place-items-center rounded-[14px] bg-primary text-lg font-bold text-white"
        >
          管
        </div>
        <h1 class="mt-4 mb-1 text-h2 font-semibold text-title">内容管理后台</h1>
        <p class="m-0 text-caption text-muted">译练 CET · 词汇审核与发布</p>
      </div>

      <el-form label-position="top" @submit.prevent="login">
        <el-form-item label="用户名">
          <el-input
            v-model="username"
            placeholder="请输入管理员用户名"
            autocomplete="username"
            @keyup.enter="login"
          />
        </el-form-item>
        <el-form-item label="密码">
          <el-input
            v-model="password"
            type="password"
            show-password
            placeholder="请输入密码"
            autocomplete="current-password"
            @keyup.enter="login"
          />
        </el-form-item>

        <p v-if="errorMessage" class="mb-3 text-[13px] text-danger">
          {{ errorMessage }}
        </p>

        <el-button
          type="primary"
          class="w-full"
          :loading="loading"
          @click="login"
        >
          登录
        </el-button>
      </el-form>

      <p class="mt-5 text-[11px] leading-relaxed text-muted">
        仅限内容管理员访问。账号凭据由服务端环境变量配置，密码以哈希形式存储，不保存明文。
      </p>
    </div>
  </div>
</template>
