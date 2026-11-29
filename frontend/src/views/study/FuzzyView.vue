<script setup lang="ts">
import { studyApi } from '@/api/modules/study'
import StudyList from '@/components/study/StudyList.vue'
</script>

<template>
  <StudyList
    title="模糊词汇"
    description="自评「模糊」不会降低复习档位，只是按当前档位重排复习时间。"
    :load="studyApi.fuzzy"
    empty-text="暂无模糊词汇"
  />
</template>
