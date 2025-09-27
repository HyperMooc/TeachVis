<script>
import ConsolePanel from './components/ConsolePanel.vue'
import VideoPlayer from './components/VideoPlayer.vue'
import TeachingAnalysis from './components/TeachingAnalysis.vue'
import TimelineAnalysis from './components/TimelineAnalysis.vue'

export default {
  name: 'App',
  components: {
    ConsolePanel,
    VideoPlayer,
    TeachingAnalysis,
    TimelineAnalysis
  },
  data() {
    return {
      currentVideoUrl: ''
    }
  },
  methods: {
    handleVideoUpload(videoUrl) {
      this.currentVideoUrl = videoUrl
    }
  }
}
</script>

<template>
  <div class="app-outer">
    <div class="app-container">
      <div class="top-row">
        <div class="side-panel">
          <ConsolePanel class="console-panel" @video-uploaded="handleVideoUpload" />
        </div>
        <div class="video-panel">
          <div class="video-player-outer">
            <template v-if="currentVideoUrl">
              <VideoPlayer class="video-player" :videoUrl="currentVideoUrl" />
            </template>
            <template v-else>
              <div class="blank-panel">请先上传视频</div>
            </template>
          </div>
        </div>
        <div class="side-panel">
          <template v-if="currentVideoUrl">
            <TeachingAnalysis class="teaching-analysis" />
          </template>
          <template v-else>
            <div class="blank-panel"></div>
          </template>
        </div>
      </div>
      <div class="bottom-row">
        <template v-if="currentVideoUrl">
          <TimelineAnalysis class="timeline-analysis" />
        </template>
        <template v-else>
          <div class="timeline-analysis blank-panel"></div>
        </template>
      </div>
    </div>
  </div>
</template>

<style>
html, body, #app {
  height: 100%;
  margin: 0;
  padding: 0;
}
.app-outer {
  width: 100vw;
  height: 100vh;
  min-height: 100vh;
  min-width: 100vw;
  display: flex;
  justify-content: center;
  align-items: center;
  background: #f8f9fa;
}
.app-container {
  width: 80vw;
  height: 100vh;
  min-height: 100vh;
  max-width: 1600px;
  max-height: 1100px;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  justify-content: stretch;
  align-items: stretch;
}

.top-row, .bottom-row {
  width: 100%;
  display: flex;
  flex-direction: row;
  margin-top: 10px;
}

.top-row {
  height: 50vh;
  min-height: 0;

}

.bottom-row {

  height: 50vh;
  min-height: 0;
}

.side-panel {
  width: calc(19vw - 7.5px);
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.console-panel, .teaching-analysis {
  width: 100%;
  height: 100%;
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
}

.video-panel {
  width: calc(60vw - 15px);
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.video-player-outer {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.video-player {
  /* 先用50vh*16/9为宽，50vh为高，最大宽度不超过60vw */
  height: 50vh;
  width: calc(50vh * 16 / 9);
  max-width: 60vw;
  max-height: 50vh;
  border-radius: 16px;
  background: rgba(128,128,128,0.1);
  border: 1.5px solid rgba(128,128,128,0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
}

/* 当宽度受限时，自动调整高度以保持16:9 */
@media (max-aspect-ratio: 16/9) {
  .video-player {
    width: 60vw;
    height: calc(60vw * 9 / 16);
    max-height: 50vh;
  }
}

.timeline-analysis {
  width: 96%;
  height: 96%;

  border-radius: 16px;
  background: rgba(128,128,128,0.1);
  border: 1.5px solid rgba(128,128,128,0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
}
.blank-panel {
  width: 100%;
  height: 100%;
  background: #fff;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #bbb;
  font-size: 18px;
  box-sizing: border-box;
}
</style>
