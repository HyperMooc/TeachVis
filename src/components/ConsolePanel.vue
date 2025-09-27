<template>
  <div class="console-panel">
    <!-- 标题部分 -->
    <div class="panel-title">
      <h2>ControlPanel</h2>
    </div>

    <!-- 上部分：基本信息 -->
    <div class="top-section">
      <div class="course-info">
        <div class="info-item">
          <span class="label">Course name:</span>
          <div class="content-area">
            <button class="upload-btn" @click="triggerFileInput" v-if="!videoUploaded">
              upload video
            </button>
            <span class="value" v-else>{{ courseInfo.courseTitle }}</span>
          </div>
        </div>
        <div class="info-item">
          <span class="label">Instructor:</span>
          <div class="content-area">
            <span class="value">{{ videoUploaded ? courseInfo.teacher : '' }}</span>
          </div>
        </div>
        <div class="info-item">
          <span class="label">Video duration:</span>
          <div class="content-area">
            <span class="value">{{ videoUploaded ? courseInfo.time : '' }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 分界线 -->
    <div class="divider"></div>

    <!-- 下部分：教学样式和统计信息 -->
    <div class="bottom-section">
      <div class="lecture-style-section">
        <div class="style-header">
          <h3>Lecture Style</h3>
          <div class="style-container" v-if="videoUploaded">
            <div 
              v-for="(style, index) in availableStyles" 
              :key="index"
              class="style-item"
              :class="getStyleClass(style)"
            >
              <img :src="getStyleIcon(style)" :alt="style" class="style-icon" />
              <span class="style-label">{{ getStyleLabel(style) }}</span>
            </div>
          </div>
          <div v-else class="empty-style">未上传视频</div>
        </div>
      </div>

      <div class="statistics-section">
        <div class="stats-row">
          <div class="stat-item">
            <span class="stat-label">concept:</span>
            <span class="stat-value">{{ videoUploaded ? conceptCount : '' }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">image:</span>
            <span class="stat-value">{{ videoUploaded ? imageCount : '' }}</span>
          </div>
        </div>
        <div class="stats-row">
          <div class="stat-item">
            <span class="stat-label">text-block:</span>
            <span class="stat-value">{{ videoUploaded ? textCount : '' }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">code-block:</span>
            <span class="stat-value">{{ videoUploaded ? codeCount : '' }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 隐藏的文件输入 -->
    <input
      type="file"
      ref="fileInput"
      accept="video/*"
      style="display: none"
      @change="handleFileUpload"
    >
  </div>
</template>

<script>
import styleData from '../data/style/style.json'
import contentData from '../data/content/content_llm.json'

export default {
  name: 'ConsolePanel',
  data() {
    return {
      videoUploaded: false,
      videoName: '',
      courseInfo: {
        courseTitle: '',
        teacher: '',
        time: ''
      },
      conceptCount: 0,
      imageCount: 0,
      textCount: 0,
      codeCount: 0,
      availableStyles: []
    }
  },
  methods: {
    triggerFileInput() {
      this.$refs.fileInput.click()
    },
    handleFileUpload(event) {
      const file = event.target.files[0]
      if (file) {
        this.videoUploaded = true
        this.videoName = file.name
        this.loadContentData()
        // 创建视频URL
        const videoUrl = URL.createObjectURL(file)
        // 触发事件，将视频URL传递给父组件
        this.$emit('video-uploaded', videoUrl)
      }
    },
    loadContentData() {
      // 从 style.json 读取课程信息
      if (styleData) {
        this.courseInfo.courseTitle = styleData.courseTitle || ''
        this.courseInfo.teacher = styleData.teacher || ''
        this.courseInfo.time = styleData.time || ''
      }
      
      // 从 content.json 读取数据
      if (contentData && contentData.length > 0) {
        // 统计各种内容数量
        this.analyzeContent(contentData)
      }
      
      // 从 style.json 读取可用的样式类型
      if (styleData && styleData.timeline) {
        this.extractAvailableStyles(styleData.timeline)
      }
    },
    analyzeContent(contentData) {
      let concepts = 0
      let images = 0
      let texts = 0
      let codes = 0
      
      console.log('开始分析内容数据:', contentData)
      
      contentData.forEach((section, sectionIndex) => {
        console.log(`分析第${sectionIndex + 1}个section:`, section.content)
        
        // 统计概念数量（所有children的总数，包括嵌套的children）
        if (section.children) {
          const childCount = this.countAllChildren(section.children)
          concepts += childCount
          console.log(`第${sectionIndex + 1}个section的children总数:`, childCount)
        }
        
        // 统计幻灯片中的内容
        if (section.slides) {
          console.log(`第${sectionIndex + 1}个section的slides:`, section.slides)
          section.slides.forEach(slide => {
            const slideKey = `slide${slide}`
            if (section[slideKey]) {
              console.log(`slide${slide}的内容:`, section[slideKey])
              section[slideKey].forEach(item => {
                // 或者使用正则表达式进行匹配
                if (/^pic/.test(item)) {
                  images++
                } else if (/^text/.test(item)) {
                  texts++
                } else if (/^code/.test(item)) {
                  codes++
                }
              })
            }
          })
        }
      })
      
      console.log('统计结果:', {
        concepts,
        images,
        texts,
        codes
      })
      
      this.conceptCount = concepts
      this.imageCount = images
      this.textCount = texts
      this.codeCount = codes
    },
    countAllChildren(children) {
      let count = 0
      children.forEach(child => {
        count++ // 计数当前child
        if (child.children) {
          count += this.countAllChildren(child.children) // 递归计数嵌套的children
        }
      })
      return count
    },
    extractAvailableStyles(timeline) {
      const styles = new Set()
      timeline.forEach(segment => {
        if (Array.isArray(segment.style)) {
          segment.style.forEach(style => styles.add(style))
        } else {
          styles.add(segment.style)
        }
      })
      this.availableStyles = Array.from(styles)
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
    }
  }
}
</script>

<style scoped>
.console-panel {
  background: #fff;
  border: 1.5px solid #bbb;
  border-radius: 20px;
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
  position: relative;
  overflow: hidden;
}

/* 标题部分样式 */
.panel-title {
  width: 100%;
  background-color: #e4e4e4;
  padding: 4px 15px;
  flex-shrink: 0;
}

.panel-title h2 {
  margin: 0;
  color: #333;
  font-size: 16px;
  font-weight: 600;
}

/* 上部分样式 */
.top-section {
  padding: 15px 15px 0 15px;
  flex: 1;
  width: 90%;
}

.course-info {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 0;
}

.label {
  font-weight: 500;
  color: #666;
  min-width: 100px;
  text-align: left;
  font-size: 15px;
  flex-shrink: 0;
}

.content-area {
  flex: 1;
  display: flex;
  justify-content: flex-end;
  align-items: center;
}

.value {
  color: #333;
  font-weight: 400;
  font-size: 15px;
  text-align: right;
}

.upload-btn {
  padding: 6px 12px;
  background-color: #4d7d5d;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: background-color 0.3s;
}

.upload-btn:hover {
  background-color: #d3fade;
}

/* 分界线 */
.divider {
  height: 1px;
  background-color: #ddd;
  margin: 0 15px;
  width: 90%;
  margin-bottom: 15px;
}

/* 下部分样式 */
.bottom-section {
  padding: 0 15px 15px 15px;
  flex: 1.5;
}

.lecture-style-section {
  margin-bottom: 15px;
}

.style-header {
  display: flex;
  align-items: center;
  gap: 15px;
}

.style-header h3 {
  margin: 0;
  color: #333;
  font-size: 14px;
  font-weight: 600;
  text-align: left;
  flex-shrink: 0;
}

.style-container {
  display: flex;
  gap: 8px;
  align-items: center;
}

.empty-style {
  color: #999;
  font-size: 12px;
  font-style: italic;
}

.style-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  padding: 6px 8px;
  font-size: 9px;
  color: white;
  font-weight: bold;
  text-align: center;
  min-height: 25px;
  min-width: 40px;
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
  width: 14px;
  height: 14px;
  margin-bottom: 2px;
}

.style-label {
  font-size: 7px;
  line-height: 1;
}

.statistics-section {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.stats-row {
  display: flex;
  gap: 20px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 0;
  border-bottom: 1px solid #f0f0f0;
  flex: 1;
}

.stat-label {
  color: #666;
  font-weight: 500;
  font-size: 12px;
}

.stat-value {
  color: #333;
  font-weight: 600;
  font-size: 16px;
}
</style> 