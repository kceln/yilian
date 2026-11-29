import { computed, ref } from 'vue'

import type { RecitePrompt, SessionResultOut } from '@/types/study'

/**
 * 背诵会话的界面状态。
 *
 * 只保存「当前题、是否已显示答案、提交中」这类界面状态；
 * 进度、档位、下次复习时间一律以服务端返回为准，前端不自己算。
 */
export function useStudySession() {
  /** 当前卡片题面 */
  const current = ref<RecitePrompt | null>(null)

  /** 是否已显示中文释义 */
  const revealed = ref(false)

  /** 是否正在提交评分 */
  const submitting = ref(false)

  /** 本组结果（会话完成时填充） */
  const result = ref<SessionResultOut | null>(null)

  /** 当前进度（服务端返回） */
  const answered = ref(0)
  const total = ref(0)

  /** 进度文案，例如 8/20 */
  const progressText = computed(() => `${answered.value}/${total.value}`)

  /** 进度百分比，供进度条使用 */
  const progressPercent = computed(() => {
    if (total.value === 0) return 0
    return Math.round((answered.value / total.value) * 100)
  })

  function setCard(prompt: RecitePrompt): void {
    current.value = prompt
    revealed.value = false
  }

  function reveal(): void {
    revealed.value = true
  }

  function reset(): void {
    current.value = null
    revealed.value = false
    submitting.value = false
    result.value = null
    answered.value = 0
    total.value = 0
  }

  return {
    current,
    revealed,
    submitting,
    result,
    answered,
    total,
    progressText,
    progressPercent,
    setCard,
    reveal,
    reset,
  }
}
