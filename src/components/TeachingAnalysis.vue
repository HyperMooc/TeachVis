<template>
  <div class="teaching-analysis">
    <div class="panel">
      <TeachingAnalysisBottom />
    </div>
    <div class="panel">
      <TeachingAnalysisTop />
    </div>
  </div>
</template>

<script>
import TeachingAnalysisTop from './TeachingAnalysisTop.vue'
import TeachingAnalysisBottom from './TeachingAnalysisBottom.vue'
export default {
  name: 'TeachingAnalysis',
  components: {
    TeachingAnalysisTop,
    TeachingAnalysisBottom
  }
}
</script>

<style scoped>
.teaching-analysis {
  background-color: rgb(255, 255, 255);
  border: 1px solid rgba(128, 128, 128, 0.3);
  border-radius: 16px;
  padding: 8px;
  width: 100vw;
  height: 50vh;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.panel {
  min-height: 0;
  display: flex;
}

/* 将更多高度分配给 TeachingAnalysisTop 所在的第二个面板 */
.panel:first-child { /* TeachingAnalysisBottom */
  flex: 1;
}
.panel:last-child { /* TeachingAnalysisTop */
  flex: 1.5;
}
</style> 