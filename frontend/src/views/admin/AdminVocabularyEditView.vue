<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'

import { adminApi } from '@/api/modules/admin'
import {
  DIFFICULTY_LABELS,
  EXAM_TYPE_LABELS,
  ITEM_TYPE_LABELS,
  PART_OF_SPEECH_LABELS,
  REVIEW_STATUS_LABELS,
  SOURCE_KIND_LABELS,
  TOPIC_LABELS,
} from '@/constants/admin'
import type { AdminVocabularyDetail } from '@/types/admin'

const route = useRoute()
const router = useRouter()
const itemId = Number(route.params.id)

const loading = ref(true)
const errorMessage = ref('')
const detail = ref<AdminVocabularyDetail | null>(null)
const saving = ref(false)

// 编辑表单（本地副本）
const editHeadword = ref('')
const editPhoneticBr = ref('')
const editPhoneticUs = ref('')
const editDifficulty = ref('')
const editTopics = ref<string[]>([])
const editExamTypes = ref<string[]>([])
const editSenses = ref<{ part_of_speech: string | null; meaning_cn: string; usage_note: string | null }[]>([])
const editExamples = ref<{ english_text: string; chinese_text: string }[]>([])

const topicOptions = Object.entries(TOPIC_LABELS).map(([value, label]) => ({ value, label }))
const examOptions = Object.entries(EXAM_TYPE_LABELS).map(([value, label]) => ({ value, label }))
const posOptions = Object.entries(PART_OF_SPEECH_LABELS).map(([value, label]) => ({ value, label }))
const difficultyOptions = Object.entries(DIFFICULTY_LABELS).map(([value, label]) => ({ value, label }))

async function load(): Promise<void> {
  loading.value = true
  errorMessage.value = ''
  try {
    detail.value = await adminApi.detail(itemId)
    fillForm()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '加载失败'
  } finally {
    loading.value = false
  }
}

function fillForm(): void {
  const d = detail.value
  if (!d) return
  editHeadword.value = d.display_text
  editPhoneticBr.value = d.phonetic_br ?? ''
  editPhoneticUs.value = d.phonetic_us ?? ''
  editDifficulty.value = d.difficulty
  editTopics.value = [...d.topics]
  editExamTypes.value = [...d.exam_types]
  editSenses.value = d.senses.map((s) => ({
    part_of_speech: s.part_of_speech,
    meaning_cn: s.meaning_cn,
    usage_note: s.usage_note,
  }))
  editExamples.value = d.examples.map((e) => ({
    english_text: e.english_text,
    chinese_text: e.chinese_text,
  }))
}

const isWord = computed(() => detail.value?.item_type === 'word')

function addSense(): void {
  editSenses.value.push({ part_of_speech: null, meaning_cn: '', usage_note: null })
}
function removeSense(index: number): void {
  editSenses.value.splice(index, 1)
}
function addExample(): void {
  editExamples.value.push({ english_text: '', chinese_text: '' })
}
function removeExample(index: number): void {
  editExamples.value.splice(index, 1)
}

async function save(): Promise<void> {
  if (!editHeadword.value.trim()) {
    ElMessage.warning('词头不能为空')
    return
  }
  saving.value = true
  try {
    await adminApi.edit(itemId, {
      headword: editHeadword.value.trim(),
      phonetic_br: editPhoneticBr.value.trim() || null,
      phonetic_us: editPhoneticUs.value.trim() || null,
      difficulty: editDifficulty.value || null,
      senses: editSenses.value.map((s) => ({
        part_of_speech: s.part_of_speech,
        meaning_cn: s.meaning_cn,
        usage_note: s.usage_note || null,
      })),
      examples: editExamples.value.map((e) => ({
        english_text: e.english_text,
        chinese_text: e.chinese_text,
        target_text: '',
        target_start: 0,
        target_end: 0,
      })),
      topics: editTopics.value,
      exam_types: editExamTypes.value,
    })
    ElMessage.success('已保存')
    await load()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '保存失败')
  } finally {
    saving.value = false
  }
}

async function action(
  name: 'publish' | 'approve' | 'reject' | 'unpublish' | 'markReview',
): Promise<void> {
  const text: Record<string, string> = {
    publish: '通过并发布',
    approve: '通过审核',
    reject: '退回修改',
    unpublish: '下架',
    markReview: '标记待复核',
  }
  try {
    await ElMessageBox.confirm(`确定对「${detail.value?.display_text}」执行「${text[name]}」吗？`, '确认', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    })
  } catch {
    return
  }
  try {
    if (name === 'publish') await adminApi.publish(itemId)
    else if (name === 'approve') await adminApi.approve(itemId)
    else if (name === 'reject') await adminApi.reject(itemId)
    else if (name === 'unpublish') await adminApi.unpublish(itemId)
    else await adminApi.markReview(itemId)
    ElMessage.success('操作成功')
    await load()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '操作失败')
  }
}

onMounted(load)
</script>

<template>
  <div class="flex flex-col gap-4">
    <header class="flex items-center justify-between">
      <div>
        <el-button text @click="router.back()">← 返回</el-button>
        <h1 class="mt-1 mb-0 text-h1 font-semibold text-title">
          {{ detail?.display_text ?? '词汇详情' }}
        </h1>
      </div>
      <div class="flex gap-2">
        <el-button
          v-if="detail && !detail.is_published"
          type="success"
          @click="action('publish')"
        >
          通过并发布
        </el-button>
        <el-button v-else-if="detail" type="danger" @click="action('unpublish')">下架</el-button>
        <el-button v-if="detail && detail.review_status !== 'rejected'" type="warning" @click="action('reject')">
          退回修改
        </el-button>
      </div>
    </header>

    <div v-if="loading" class="rounded-card border border-line bg-surface p-8 text-muted">
      加载中…
    </div>
    <div v-else-if="errorMessage" class="rounded-card border border-line bg-surface p-8">
      <p class="m-0 text-danger">{{ errorMessage }}</p>
      <el-button class="mt-3" @click="load">重试</el-button>
    </div>

    <template v-else-if="detail">
      <!-- 状态信息 -->
      <div class="rounded-card border border-line bg-surface p-4 shadow-card">
        <div class="flex flex-wrap gap-4 text-caption text-body">
          <span>类型：{{ ITEM_TYPE_LABELS[detail.item_type] ?? detail.item_type }}</span>
          <span>审核：{{ REVIEW_STATUS_LABELS[detail.review_status] ?? detail.review_status }}</span>
          <span>发布：{{ detail.is_published ? '已发布' : '未发布' }}</span>
          <span>来源：{{ SOURCE_KIND_LABELS[detail.source_kind ?? ''] ?? detail.source_kind ?? '—' }}</span>
        </div>
        <p v-if="detail.source_name" class="mt-1 mb-0 text-caption text-muted">
          来源名称：{{ detail.source_name }}
        </p>
      </div>

      <!-- 编辑表单 -->
      <div class="rounded-card border border-line bg-surface p-5 shadow-card">
        <h2 class="mt-0 mb-4 text-h3 font-semibold text-title">基础信息</h2>
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <el-form-item label="英文词头">
            <el-input v-model="editHeadword" />
          </el-form-item>
          <el-form-item label="难度">
            <el-select v-model="editDifficulty" placeholder="难度" class="w-full">
              <el-option v-for="o in difficultyOptions" :key="o.value" :value="o.value" :label="o.label" />
            </el-select>
          </el-form-item>
          <el-form-item v-if="isWord" label="英式音标">
            <el-input v-model="editPhoneticBr" placeholder="/.../" />
          </el-form-item>
          <el-form-item v-if="isWord" label="美式音标">
            <el-input v-model="editPhoneticUs" placeholder="/.../" />
          </el-form-item>
        </div>

        <div class="mt-2 grid grid-cols-1 gap-4 sm:grid-cols-2">
          <el-form-item label="主题">
            <el-select v-model="editTopics" multiple filterable placeholder="选择主题" class="w-full">
              <el-option v-for="o in topicOptions" :key="o.value" :value="o.value" :label="o.label" />
            </el-select>
          </el-form-item>
          <el-form-item label="考试级别">
            <el-select v-model="editExamTypes" multiple placeholder="选择级别" class="w-full">
              <el-option v-for="o in examOptions" :key="o.value" :value="o.value" :label="o.label" />
            </el-select>
          </el-form-item>
        </div>

        <h2 class="mt-5 mb-3 text-h3 font-semibold text-title">释义</h2>
        <div v-for="(s, i) in editSenses" :key="i" class="mb-3 flex items-start gap-2">
          <el-select
            v-if="isWord"
            v-model="s.part_of_speech"
            placeholder="词性"
            class="w-32 shrink-0"
            clearable
          >
            <el-option v-for="o in posOptions" :key="o.value" :value="o.value" :label="o.label" />
          </el-select>
          <el-input v-model="s.meaning_cn" placeholder="中文释义" />
          <el-input v-model="s.usage_note" placeholder="用法说明（可选）" class="w-40 shrink-0" />
          <el-button text type="danger" @click="removeSense(i)">删</el-button>
        </div>
        <el-button size="small" @click="addSense">+ 添加释义</el-button>

        <h2 class="mt-5 mb-3 text-h3 font-semibold text-title">例句</h2>
        <div v-for="(e, i) in editExamples" :key="i" class="mb-3 flex items-start gap-2">
          <el-input v-model="e.english_text" placeholder="英文例句" />
          <el-input v-model="e.chinese_text" placeholder="中文翻译" class="w-56 shrink-0" />
          <el-button text type="danger" @click="removeExample(i)">删</el-button>
        </div>
        <el-button size="small" @click="addExample">+ 添加例句</el-button>

        <div class="mt-6 flex gap-2">
          <el-button type="primary" :loading="saving" @click="save">保存修改</el-button>
          <el-button @click="load">放弃修改</el-button>
        </div>
      </div>
    </template>
  </div>
</template>
