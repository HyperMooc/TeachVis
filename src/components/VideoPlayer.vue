<template>
  <div class="video-player">
    <video
      v-if="videoUrl"
      ref="videoElement"
      :src="videoUrl"
      controls
      class="video-element"
    ></video>
    <div v-else class="placeholder">
      请上传视频
    </div>
  </div>
</template>

<script>
export default {
  name: 'VideoPlayer',
  props: {
    videoUrl: {
      type: String,
      default: ''
    }
  },
  watch: {
    videoUrl(newUrl) {
      if (newUrl && this.$refs.videoElement) {
        this.$refs.videoElement.load()
      }
    }
  }
}
</script>

<style scoped>
.video-player {
  /* 高度为50vh，宽度为16:9比例，最大宽度不超过父容器 */
  height: 50vh;
  width: calc(50vh * 16 / 9);
  max-width: 100%;
  max-height: 50vh;
  border-radius: 16px;
  background: #fff;
  border: 1.5px solid #bbb;
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  overflow: hidden;
}

.video-element {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.placeholder {
  color: #666;
  font-size: 16px;
}

/* 当宽度受限时，自动调整高度以保持16:9 */
@media (max-aspect-ratio: 16/9) {
  .video-player {
    width: 100vw;
    max-width: 100%;
    height: calc(100vw * 9 / 16);
    max-height: 50vh;
  }
}
</style> 