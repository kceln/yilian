<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()
</script>

<template>
  <div class="grid min-h-screen place-items-center bg-[#f5f7fb] px-6">
    <div class="text-center">
      <p class="m-0 text-6xl font-bold tracking-tight text-brand-600">404</p>
      <h1 class="mt-4 mb-2 text-xl font-semibold text-slate-800">
        页面不存在
      </h1>
      <p class="m-0 text-sm text-slate-500">
        你访问的地址暂未开放，或已在版本迭代中移除。
      </p>
      <el-button class="mt-6" type="primary" @click="router.push('/')">
        返回首页
      </el-button>
    </div>
  </div>
</template>
