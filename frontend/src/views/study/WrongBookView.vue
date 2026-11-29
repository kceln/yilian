<script setup lang="ts">
import { Aim, Collection } from '@element-plus/icons-vue'
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { studyApi } from '@/api/modules/study'
import StatePlaceholder from '@/components/learning/StatePlaceholder.vue'
import type { WrongBookCenter } from '@/types/study'

const router = useRouter()

const data = ref<WrongBookCenter | null>(null)
const loading = ref(true)
const errorMessage = ref('')

// 筛选与排序
const topic = ref('')
const examType = ref('')
const itemType = ref('')
const sort = ref<'recent' | 'count'>('recent')
const keyword = ref('')
const searching = ref(false)

const topics = [
  { code: '', label: '不限主题' },
  { code: 'traditional_culture', label: '中国传统文化' },
  { code: 'traditional_festivals', label: '传统节日' },
  { code: 'food_culture', label: '饮食文化' },
  { code: 'architecture', label: '建筑文化' },
  { code: 'history', label: '历史与文化遗产' },
  { code: 'education', label: '教育' },
  { code: 'science_technology', label: '科技' },
  { code: 'economy', label: '经济' },
  { code: 'ecology_environment', label: '生态环境' },
  { code: 'social_life', label: '社会生活' },
]

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await studyApi.wrongBookCenter({
      topic: topic.value || undefined,
      exam_type: examType.value || undefined,
      item_type: itemType.value || undefined,
      sort: sort.value,
      keyword: keyword.value || undefined,
    })
    data.value = response.data
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '加载错词本失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)

function applyFilter(): void {
  void load()
}

function resetFilter(): void {
  topic.value = ''
  examType.value = ''
  itemType.value = ''
  sort.value = 'recent'
  keyword.value = ''
  void load()
}

function search(): void {
  searching.value = true
  load().finally(() => {
    searching.value = false
  })
}

/** 错词专项重练：进入练习首页（错词专项模式） */
function drillWrong(): void {
  void router.push({ path: '/drill', query: { special: 'wrong' } })
}

/** 直接背诵：跳转到背诵页 */
function recite(): void {
  void router.push('/recite')
}
</script>

<template>
  <div class="flex flex-col gap-4 sm:gap-5">
    <header>
      <h1 class="m-0 text-h1 font-semibold text-title">错词强化中心</h1>
      <p class="mt-1.5 mb-0 text-[13px] text-muted">
        答错的词集中在这里，可按主题、级别、类型筛选，按错误次数或最近错误时间排序。
      </p>
    </header>

    <StatePlaceholder v-if="loading" kind="loading" :rows="2" />

    <StatePlaceholder
      v-else-if="errorMessage"
      kind="error"
      title="错词本加载失败"
      :description="errorMessage"
      @retry="load"
    />

    <template v-else-if="data">
      <!-- 统计卡片 -->
      <section class="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div class="rounded-card border border-line bg-surface p-4 shadow-card">
          <p class="m-0 text-[1.75rem] font-semibold leading-tight text-title">
            {{ data.stats.total }}
          </p>
          <p class="mt-1 mb-0 text-caption text-muted">错词总数</p>
        </div>
        <div class="rounded-card border border-line bg-surface p-4 shadow-card">
          <p class="m-0 text-[1.75rem] font-semibold leading-tight text-danger">
            {{ data.stats.today_new }}
          </p>
          <p class="mt-1 mb-0 text-caption text-muted">今日新增错词</p>
        </div>
        <div class="rounded-card border border-line bg-surface p-4 shadow-card">
          <p class="m-0 text-[1.75rem] font-semibold leading-tight text-warning">
            {{ data.stats.to_remaster }}
          </p>
          <p class="mt-1 mb-0 text-caption text-muted">待重新掌握</p>
        </div>
        <div class="rounded-card border border-line bg-surface p-4 shadow-card">
          <p class="m-0 text-[1.75rem] font-semibold leading-tight text-primary">
            {{ data.stats.remastered }}
          </p>
          <p class="mt-1 mb-0 text-caption text-muted">已重新掌握</p>
        </div>
      </section>

      <!-- 操作入口 -->
      <section class="flex flex-wrap gap-2">
        <el-button type="primary" @click="drillWrong">
          <el-icon class="mr-1"><Collection /></el-icon>
          错词专项重练
        </el-button>
        <el-button @click="recite">
          <el-icon class="mr-1"><Aim /></el-icon>
          开始背诵
        </el-button>
      </section>

      <!-- 筛选与排序 -->
      <section class="flex flex-col gap-3 rounded-card border border-line bg-surface p-4 shadow-card">
        <div class="grid grid-cols-1 gap-3 sm:grid-cols-4">
          <el-select v-model="topic" placeholder="按主题筛选" clearable @change="applyFilter">
            <el-option v-for="t in topics" :key="t.code" :label="t.label" :value="t.code" />
          </el-select>
          <el-select v-model="examType" placeholder="按级别筛选" clearable @change="applyFilter">
            <el-option label="四级" value="cet4" />
            <el-option label="六级" value="cet6" />
          </el-select>
          <el-select v-model="itemType" placeholder="按类型筛选" clearable @change="applyFilter">
            <el-option label="单词" value="word" />
            <el-option label="词组" value="phrase" />
          </el-select>
          <el-select v-model="sort" @change="applyFilter">
            <el-option label="按最近错误时间" value="recent" />
            <el-option label="按错误次数" value="count" />
          </el-select>
        </div>
        <div class="flex gap-2">
          <el-input
            v-model="keyword"
            placeholder="搜索英文词头"
            clearable
            class="flex-1"
            @keyup.enter="search"
            @clear="search"
          />
          <el-button :loading="searching" @click="search">搜索</el-button>
          <el-button text @click="resetFilter">重置</el-button>
        </div>
      </section>

      <!-- 错词列表 -->
      <StatePlaceholder
        v-if="data.items.length === 0"
        kind="empty"
        title="没有符合条件的错词"
        description="调整筛选条件，或先完成一次练习/背诵。"
      />

      <section v-else class="flex flex-col gap-2">
        <RouterLink
          v-for="item in data.items"
          :key="item.item_id"
          :to="`/vocabulary/${item.item_id}`"
          class="flex items-center justify-between gap-3 rounded-card border border-line bg-surface px-4 py-3 shadow-card no-underline transition-shadow hover:shadow-card-hover"
        >
          <div class="min-w-0 flex-1">
            <div class="flex items-center gap-2">
              <p class="m-0 truncate text-h3 font-medium text-title">{{ item.display_text }}</p>
              <span class="shrink-0 rounded-pill bg-brand-50 px-2 py-0.5 text-[11px] text-muted">
                {{ item.item_type === 'word' ? '单词' : '词组' }}
              </span>
            </div>
            <p class="mt-0.5 mb-0 truncate text-caption text-muted">{{ item.meaning }}</p>
            <p class="mt-1 mb-0 flex flex-wrap items-center gap-x-3 gap-y-0.5 text-[11px] text-muted">
              <span>答错 {{ item.wrong_count }} 次</span>
              <span v-if="item.last_wrong_at">最近错误：{{ item.last_wrong_at?.slice(0, 10) }}</span>
              <span class="font-medium text-body">{{ item.status_label }}</span>
              <span v-if="item.due_date">下次复习：{{ item.due_date }}</span>
              <span v-if="item.exam_types.length">{{ item.exam_types.join(' / ').toUpperCase() }}</span>
            </p>
          </div>
          <span class="shrink-0 text-caption text-primary">查看</span>
        </RouterLink>
      </section>
    </template>
  </div>
</template>
