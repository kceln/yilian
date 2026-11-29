<script setup lang="ts">
import { studyApi } from '@/api/modules/study'
import StudyList from '@/components/study/StudyList.vue'
</script>

<template>
  <StudyList
    title="待复习"
    description="到期待复习的词，按最久未复习的优先排列。"
    :load="studyApi.due"
    empty-text="暂无待复习的词"
  />
</template>
