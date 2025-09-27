<template>
  <div class="timeline-analysis">
    <TimelineAnalysisTop />
    <TimelineAnalysisBottom />
  </div>
</template>

<script>
import TimelineAnalysisTop from './TimelineAnalysisTop.vue'
import TimelineAnalysisBottom from './TimelineAnalysisBottom.vue'

export default {
  name: 'TimelineAnalysis',
  components: {
    TimelineAnalysisTop,
    TimelineAnalysisBottom
  }
}
</script>

<style scoped>
.timeline-analysis {
  background-color: rgb(255, 255, 255);
  border: 1px solid rgba(128, 128, 128, 0.3);
  border-radius: 8px;
  padding: 15px;
  width: 100%;
  height: 90%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: space-between;
}
</style> 