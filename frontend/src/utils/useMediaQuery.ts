import { onBeforeUnmount, ref, type Ref } from 'vue'

/**
 * 响应式媒体查询。
 * 用于「移动端换一种交互方式」这类 JS 层判断（例如标注在手机上改用底部抽屉），
 * 纯布局差异仍然交给 Tailwind 断点，避免两套断点体系互相打架。
 */
export function useMediaQuery(query: string): Ref<boolean> {
  const matches = ref(false)

  if (typeof window !== 'undefined' && typeof window.matchMedia === 'function') {
    const mediaQuery = window.matchMedia(query)
    matches.value = mediaQuery.matches

    const handler = (event: MediaQueryListEvent): void => {
      matches.value = event.matches
    }
    mediaQuery.addEventListener('change', handler)
    onBeforeUnmount(() => mediaQuery.removeEventListener('change', handler))
  }

  return matches
}

/** < 768px：手机 */
export function useIsMobile(): Ref<boolean> {
  return useMediaQuery('(max-width: 767px)')
}

/** < 1024px：手机 + 平板竖屏，双语内容改为上下排列 */
export function useIsStacked(): Ref<boolean> {
  return useMediaQuery('(max-width: 1023px)')
}
