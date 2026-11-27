<script setup lang="ts">
import { ArrowRight } from '@element-plus/icons-vue'

import ArticleMeta from './ArticleMeta.vue'
import type { ArticleListItem } from '@/types/article'

defineProps<{ article: ArticleListItem }>()
</script>

<template>
  <!-- 用 RouterLink 而不是 click 跳转：可中键新开、可聚焦、前进后退天然正确 -->
  <RouterLink
    :to="`/learning/${article.slug}`"
    class="group flex h-full flex-col rounded-card border border-line bg-surface p-5 no-underline shadow-card transition-all duration-200 hover:-translate-y-0.5 hover:border-line-strong hover:shadow-card-hover focus-visible:ring-2 focus-visible:ring-primary/40 focus-visible:outline-none"
  >
    <h3
      class="m-0 text-h3 font-semibold text-title transition-colors group-hover:text-primary"
    >
      {{ article.title }}
    </h3>
    <p v-if="article.subtitle" class="mt-1 mb-0 text-caption text-muted">
      {{ article.subtitle }}
    </p>

    <p class="mt-2.5 mb-0 line-clamp-2 text-body text-body">
      {{ article.summary }}
    </p>

    <div class="mt-auto pt-4">
      <ArticleMeta
        :category-label="article.category_label"
        :level-label="article.level_label"
        :level="article.level"
        :estimated-minutes="article.estimated_minutes"
        :source-type="article.source_type"
        :source-label="article.source_label"
        compact
      />
      <div class="mt-3 flex items-center justify-between border-t border-line pt-3">
        <span class="text-caption text-muted">开始阅读</span>
        <el-icon
          :size="15"
          class="text-muted transition-transform duration-200 group-hover:translate-x-0.5 group-hover:text-primary"
        >
          <ArrowRight />
        </el-icon>
      </div>
    </div>
  </RouterLink>
</template>
