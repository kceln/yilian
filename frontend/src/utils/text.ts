/**
 * 文本展示工具。
 *
 * 题目与译文在内容文件里为了可读性按行折行书写（Python 源码里的多行字符串），
 * 直接渲染会得到一堆硬换行：中文被切成短行、英文句子被拆断。
 * 展示前统一合并成自然段落——中文行间不加空格，英文行间补一个空格。
 */

/** 中文段落：合并硬换行，不额外插入空格 */
export function normalizeChinese(text: string | null | undefined): string {
  if (!text) return ''
  return text
    .split(/\n+/)
    .map((line) => line.trim())
    .filter(Boolean)
    .join('')
}

/** 英文段落：合并硬换行，行间补空格 */
export function normalizeEnglish(text: string | null | undefined): string {
  if (!text) return ''
  return text
    .split(/\n+/)
    .map((line) => line.trim())
    .filter(Boolean)
    .join(' ')
}
