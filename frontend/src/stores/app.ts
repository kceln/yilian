import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

/**
 * 全局应用状态。
 * 本阶段只维护项目标识与后端连通性，后续可扩展用户信息、当前目标级别（CET-4 / CET-6）等。
 */
export const useAppStore = defineStore('app', () => {
  const projectName = ref('译练 CET')
  const projectNameEn = ref('YiLian CET')
  const targetLevel = ref<'CET-4' | 'CET-6'>('CET-4')
  const backendOnline = ref(false)

  const displayName = computed(() => `${projectName.value} ${projectNameEn.value}`)

  function setBackendOnline(online: boolean) {
    backendOnline.value = online
  }

  function setTargetLevel(level: 'CET-4' | 'CET-6') {
    targetLevel.value = level
  }

  return {
    projectName,
    projectNameEn,
    targetLevel,
    backendOnline,
    displayName,
    setBackendOnline,
    setTargetLevel,
  }
})
