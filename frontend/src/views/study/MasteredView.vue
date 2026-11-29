<script setup lang="ts">
import { studyApi } from '@/api/modules/study'
import StudyList from '@/components/study/StudyList.vue'
</script>

<template>
  <StudyList
    title="已掌握"
    description="达到间隔复习第 5 档、并在不同日期再次答对后判定为已掌握。"
    :load="studyApi.mastered"
    empty-text="暂无已掌握的词汇"
  />
</template>
