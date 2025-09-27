<template>
  <div class="timeline-analysis-top">
    <div class="timeline-container">
      <div 
        v-for="(segment, index) in timelineData" 
        :key="index"
        class="timeline-segment"
        :style="{ width: getSegmentWidth(segment) }"
      >
        <div 
          v-for="(style, styleIndex) in getStyles(segment.style)" 
          :key="styleIndex"
          class="style-block"
          :class="getStyleClass(style)"
          :style="{ height: getStyleHeight(segment.style) }"
        >
          <img :src="getStyleIcon(style)" :alt="style" class="style-icon" />
          <span class="style-label">{{ getStyleLabel(style) }}</span>
        </div>
        <!-- 只在每个segment的起始位置下方显示时间 -->
        <div class="time-label" v-if="true">
          {{ formatTime(segment.start) }}
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import styleData from '../data/style/style.json'

export default {
  name: 'TimelineAnalysisTop',
  data() {
    return {
      timelineData: styleData.timeline
    }
  },
  methods: {
    getStyles(style) {
      return Array.isArray(style) ? style : [style]
    },
    getSegmentWidth(segment) {
      const totalDuration = this.getTotalDuration()
      const segmentDuration = this.getDurationInSeconds(segment.end) - this.getDurationInSeconds(segment.start)
      return `${(segmentDuration / totalDuration) * 100}%`
    },
    getTotalDuration() {
      const lastSegment = this.timelineData[this.timelineData.length - 1]
      return this.getDurationInSeconds(lastSegment.end)
    },
    getDurationInSeconds(timeString) {
      const [hours, minutes, seconds] = timeString.split(':').map(Number)
      return hours * 3600 + minutes * 60 + seconds
    },
    getStyleHeight(style) {
      const styles = this.getStyles(style)
      return `${100 / styles.length}%`
    },
    getStyleClass(style) {
      const styleClasses = {
        'slide': 'style-slide',
        'say': 'style-say',
        'write': 'style-write'
      }
      return styleClasses[style] || 'style-default'
    },
    getStyleIcon(style) {
      const iconMap = {
        'slide': '/src/imgs/slide.png',
        'say': '/src/imgs/say.png',
        'write': '/src/imgs/write.png'
      }
      return iconMap[style] || ''
    },
    getStyleLabel(style) {
      const labelMap = {
        'slide': 'slide',
        'say': 'oral',
        'write': 'write'
      }
      return labelMap[style] || style
    },
    formatTime(timeString) {
      const [hours, minutes, seconds] = timeString.split(':').map(Number)
      return `${minutes}:${seconds}`
    }
  }
}
</script>

<style scoped>
.timeline-analysis-top {
  background-color: rgb(240, 248, 255);
  border: 1px solid rgba(128, 128, 128, 0.3);
  border-radius: 8px;
  padding: 10px;
  width: 100%;
  height: 20%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 10px;
}

.timeline-container {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  gap: 2px;
}

.timeline-segment {
  height: 100%;
  display: flex;
  flex-direction: column;
  position: relative;
}

.style-block {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  margin: 1px;
  padding: 4px;
  font-size: 10px;
  color: white;
  font-weight: bold;
  text-align: center;
  min-height: 30px;
}

.style-slide {
  background-color: #f9b2b2;
}

.style-say {
  background-color: #9fb8fd;
}

.style-write {
  background-color: #F0EFC5;
}

.style-default {
  background-color: #9E9E9E;
}

.style-icon {
  width: 16px;
  height: 16px;
  margin-bottom: 2px;
}

.style-label {
  font-size: 8px;
  line-height: 1;
}

.time-label {
  position: absolute;
  top: -24px;
  left: 0;
  transform: translateX(0);
  font-size: 8px;
  color: #666;
  white-space: nowrap;
}
</style> 