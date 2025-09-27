<template>
<div class="content-timeline-container">
  <!-- SVG连线画布 -->
  <svg class="connection-svg" :width="svgWidth" :height="svgHeight">
    <line
      v-for="(conn, idx) in connectionLines"
      :key="idx"
      :x1="conn.x1"
      :y1="conn.y1"
      :x2="conn.x2"
      :y2="conn.y2"
      :stroke="conn.highlighted ? '#bfa76a' : '#e0c3a0'"
      :stroke-width="conn.highlighted ? 3 : 2"
      :stroke-dasharray="conn.highlighted ? '0' : '6,4'"
      :opacity="conn.highlighted ? 1 : 0.5"
    />
  </svg>
  
  <div
    v-for="(block, idx) in contentBlocks"
    :key="idx"
    class="content-block"
    :style="{ flexGrow: getBlockGrow(block) }"
  >
    <div class="block-title">{{ block.content }}</div>
    <div class="slide-imgs-wrapper">
      <div class="slide-imgs-scroll">
        <div v-for="img in getBlockSlides(block)" :key="img.path" class="slide-item">
          <img :src="img.path" class="slide-img" :alt="img.sec" />
          <!-- 虚线连线 -->
          <div class="dashed-line left"></div>
          <div class="dashed-line right"></div>
          <div class="marker-line-container" :style="getMarkerContainerStyle(block, img)">
            <div class="marker-line">
              <div class="content-icons-row">
                <div v-for="(type, tidx) in getSlideContentType(img.sec)" :key="tidx" class="content-icon-wrapper">
                  <img 
                    :src="getContentIcon(type)" 
                    class="content-icon" 
                    :id="`${img.sec}${type}`"
                    @mouseenter="handleIconMouseEnter(`${img.sec}${type}`)"
                    @mouseleave="handleIconMouseLeave"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="block.children && block.children.length" class="children-bar">
                      <div
          v-for="(child, cidx) in getChildrenMerged(block)"
          :key="cidx"
          class="child-block"
          :style="getMergedChildBlockStyle(child, block)"
          @mouseenter="handleChildMouseEnter($event, child)"
          @mouseleave="handleChildMouseLeave"
        >
          <!-- 类型图标 -->
          <img 
            v-if="child.type && getTypeIcon(child.type)" 
            :src="getTypeIcon(child.type)" 
            class="type-icon" 
            :alt="child.type"
          />
          <span class="child-label">
            {{ child.content }}
          </span>
        </div>
    </div>
  </div>
  <div v-if="tooltip.visible" class="custom-tooltip" :style="{ left: tooltip.x + 'px', top: tooltip.y + 'px' }">
    {{ tooltip.content }}
  </div>
</div>
</template>

<script>
import contentData from '../data/content/content_llm.json'

export default {
  name: 'TimelineAnalysisBottom',
  data() {
    // 自动导入slide文件夹下所有png图片
    const slideModules = import.meta.glob('../slide2/*.png', { eager: true })
    // 生成 [{sec: 秒数, path: 图片路径}] 数组并按秒数排序
    const slideImgs = Object.keys(slideModules)
      .map(path => {
        const match = path.match(/(\d+)\.png$/)
        return match ? { sec: parseInt(match[1], 10), path: slideModules[path].default } : null
      })
      .filter(Boolean)
      .sort((a, b) => a.sec - b.sec)

    return {
      contentBlocks: contentData,
      slideImgs: slideImgs,
      tooltip: {
        visible: false,
        content: '',
        x: 0,
        y: 0
      },
      svgWidth: 0,
      svgHeight: 0,
      connectionLines: []
    }
  },
  mounted() {
    this.$nextTick(() => {
      setTimeout(this.safeUpdateConnectionLines, 200);
    });
    window.addEventListener('resize', this.debounce(this.safeUpdateConnectionLines, 200));
  },
  updated() {
    // 移除自动更新，避免无限循环
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.debounce(this.safeUpdateConnectionLines, 200));
  },
  computed: {
    totalGapPercent() {
      // gap总宽度占比 = (N-1)*gap/容器宽度（百分比）
      // 由于容器宽度是100%，gap px 需转为百分比
      // 但在百分比布局下，直接用calc更好
      // 这里返回内容区占比
      const n = this.contentBlocks.length;
      return ((n - 1) * GAP_PX) / this.$el?.offsetWidth || 0;
    },
    totalDuration() {
      const lastBlock = this.contentBlocks[this.contentBlocks.length - 1]
      return lastBlock.endTime
    }
  },
  methods: {
    getBlockGrow(block) {
      return block.endTime - block.startTime;
    },
    // 获取属于该内容块的slide图片
    getBlockSlides(block) {
      return this.slideImgs
        .filter(img => img.sec >= Math.floor(block.startTime) && img.sec <= Math.ceil(block.endTime))
        .map(img => ({ ...img, path: img.path })) // Ensure path is included
    },
    // 获取合并断层后的子内容块数组
    getChildrenMerged(block) {
      if (!block.children || block.children.length === 0) return []
      const children = block.children
      const merged = []
      for (let i = 0; i < children.length; i++) {
        // 第一个子主题的mergedStart强制为父主题startTime
        const startTime = (i === 0) ? block.startTime : children[i].startTime
        // 最后一个子主题的mergedEnd强制为父主题endTime
        const endTime = (i < children.length - 1) ? children[i + 1].startTime : block.endTime
        merged.push({
          ...children[i],
          mergedStart: startTime,
          mergedEnd: endTime,
          index: i // 新增index
        })
      }
      return merged
    },
    getMergedChildBlockStyle(child, parent) {
      const parentDuration = parent.endTime - parent.startTime
      const childDuration = child.mergedEnd - child.mergedStart
      const widthPercent = (childDuration / parentDuration) * 100
      // 颜色可根据下标或内容hash生成
      const colorList = ['#A7C7E7', '#F7C59F', '#B5EAD7', '#FFDAC1', '#E2F0CB', '#FFB7B2']
      const color = colorList[child.index % colorList.length]
      return {
        width: widthPercent + '%',
        height: '100%',
        background: color,
        borderRadius: '8px',
        marginRight: '2px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontSize: '10px',
        color: '#333',
        overflow: 'hidden',
        border: '1px solid #e0c3a0',
        position: 'relative',
      }
    },
    showTooltip(e, content) {
      this.tooltip.visible = true
      this.tooltip.content = content
      // 让tooltip跟随鼠标，稍微偏移一点
      this.tooltip.x = e.clientX + 10
      this.tooltip.y = e.clientY + 10
      // 监听鼠标移动，动态更新tooltip位置
      window.addEventListener('mousemove', this.moveTooltip)
    },
    moveTooltip(e) {
      this.tooltip.x = e.clientX + 10
      this.tooltip.y = e.clientY + 10
    },
    hideTooltip() {
      this.tooltip.visible = false
      window.removeEventListener('mousemove', this.moveTooltip)
    },
    highlightConnections(iconId) {
      // 高亮显示与该icon相关的所有连接
      this.clearHighlights()
      const relatedElements = document.querySelectorAll(`[data-target="${iconId}"]`)
      relatedElements.forEach(el => {
        el.classList.add('highlighted')
      })
      // 高亮icon本身
      const icon = document.getElementById(iconId)
      if (icon) {
        icon.classList.add('highlighted')
      }
      // 高亮相关的child-block
      const childBlocks = document.querySelectorAll('.child-block')
      childBlocks.forEach(block => {
        const connectionLines = block.querySelectorAll('.connection-line')
        connectionLines.forEach(line => {
          if (line.getAttribute('data-target') === iconId) {
            block.classList.add('highlighted')
          }
        })
      })
      // 延迟更新连接线，避免频繁调用
      setTimeout(() => this.safeUpdateConnectionLines(), 50);
    },
    highlightConnection(relationId) {
      // 高亮显示与relationId相关的连接
      this.clearHighlights()
      const connectionLine = document.querySelector(`[data-target="${relationId}"]`)
      if (connectionLine) {
        connectionLine.classList.add('highlighted')
      }
      const icon = document.getElementById(relationId)
              if (icon) {
          icon.classList.add('highlighted')
        }
        // 延迟更新连接线，避免频繁调用
        setTimeout(() => this.safeUpdateConnectionLines(), 50);
    },
    clearHighlights() {
      // 清除所有高亮
      document.querySelectorAll('.highlighted').forEach(el => {
        el.classList.remove('highlighted')
      })
    },
    handleChildMouseEnter(event, child) {
      this.showTooltip(event, child.content);
      this.highlightChildConnections(child, event.target);
    },
    handleChildMouseLeave() {
      this.hideTooltip();
      this.clearHighlights();
    },
    handleIconMouseEnter(iconId) {
      this.highlightConnections(iconId);
    },
    handleIconMouseLeave() {
      this.clearHighlights();
    },
    highlightChildConnections(child, childElement) {
      // 高亮显示与child相关的所有icon
      if (child.content_relation) {
        child.content_relation.forEach(relationId => {
          const icon = document.getElementById(relationId)
          if (icon) {
            icon.classList.add('highlighted')
          }
        })
        // 高亮child本身
        if (childElement) {
          childElement.classList.add('highlighted')
        }
      }
      // 延迟更新连接线，避免频繁调用
      setTimeout(() => this.safeUpdateConnectionLines(), 50);
    },
    getContentIcon(type) {
      // 提取基础类型（去掉数字后缀）
      const baseType = type.replace(/\d+$/, '');
      const iconMap = {
        text: '/src/imgs/text.png',
        pic: '/src/imgs/pic.png',
        write: '/src/imgs/write.png',
        say: '/src/imgs/say.png',
        slide: '/src/imgs/slide.png',
        teacher: '/src/imgs/teacher.png',
      };
      return iconMap[baseType] || '';
    },
    getTypeIcon(type) {
      // 根据type属性获取对应的类型图标
      const typeIconMap = {
        theory: '/src/imgs/theory.png',
        practice: '/src/imgs/practice.png',
      };
      return typeIconMap[type] || '';
    },
    getMarkerContainerStyle(block, slide) {
      // 根据图标数量动态计算宽度
      // 每个图标宽度约16px，间距2px，加上一些边距
      const iconWidth = 16;
      const iconGap = 2;
      const padding = 4;
      
      // 获取该slide的实际图标数量
      const iconCount = this.getSlideContentType(slide.sec).length;
      
      const calculatedWidth = Math.max(48, iconCount * iconWidth + (iconCount - 1) * iconGap + padding * 2);
      
      return {
        width: calculatedWidth + 'px',
        maxWidth: '120px' // 设置最大宽度避免过宽
      };
    },
    getSlideContentType(slideSec) {
      return this.slideContentTypeMap[slideSec] || []
    },
    handleChildMouseEnter(event, child) {
      this.showTooltip(event, child.content);
      this.highlightChildConnections(child);
    },
    handleChildMouseLeave() {
      this.hideTooltip();
      this.clearHighlights();
    },

    debounce(func, wait) {
      let timeout;
      return function executedFunction(...args) {
        const later = () => {
          clearTimeout(timeout);
          func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
      };
    },
    updateConnectionLines() {
      const container = this.$el;
      if (!container || !container.offsetWidth) return;
      
      this.svgWidth = container.offsetWidth;
      this.svgHeight = container.offsetHeight;
      
      const lines = [];
      const containerRect = container.getBoundingClientRect();
      
      // 遍历所有子主题，找到对应的icon并创建连线
      this.contentBlocks.forEach(block => {
        if (block.children) {
          block.children.forEach(child => {
            if (child.content_relation) {
              child.content_relation.forEach(relationId => {
                const iconEl = document.getElementById(relationId);
                if (iconEl) {
                  // 找到对应的child-block元素
                  const childBlocks = container.querySelectorAll('.child-block');
                  let targetChildBlock = null;
                  
                  for (const childBlock of childBlocks) {
                    if (childBlock.textContent.trim() === child.content) {
                      targetChildBlock = childBlock;
                      break;
                    }
                  }
                  
                  if (targetChildBlock) {
                    const iconRect = iconEl.getBoundingClientRect();
                    const childRect = targetChildBlock.getBoundingClientRect();
                    
                    // 检查元素是否在视口中
                    if (iconRect.width === 0 || childRect.width === 0) return;
                    
                    const iconBottom = {
                      x: iconRect.left + iconRect.width / 2 - containerRect.left,
                      y: iconRect.bottom - containerRect.top
                    };
                    
                    const childTop = {
                      x: childRect.left + childRect.width / 2 - containerRect.left,
                      y: childRect.top - containerRect.top
                    };
                    
                    // 判断是否高亮
                    const highlighted = iconEl.classList.contains('highlighted') || 
                                      targetChildBlock.classList.contains('highlighted');
                    
                    lines.push({
                      x1: iconBottom.x,
                      y1: iconBottom.y,
                      x2: childTop.x,
                      y2: childTop.y,
                      highlighted
                    });
                  }
                }
              });
            }
          });
        }
      });
      
      this.connectionLines = lines;
    },
    safeUpdateConnectionLines() {
      this.$nextTick(() => {
        this.updateConnectionLines();
      });
    }
  },
  created() {
    this.slideContentTypeMap = this.contentBlocks.reduce((map, block) => {
      if (block.slides) {
        block.slides.forEach(slideId => {
          if (block[`slide${slideId}`]) {
            map[slideId] = block[`slide${slideId}`]
          }
        })
      }
      return map
    }, {})
  }
}
</script>

<style scoped>
.timeline-analysis-bottom {
  background-color: rgb(255, 248, 240);
  border: 1px solid rgba(128, 128, 128, 0.3);
  border-radius: 8px;
  padding: 10px;
  width: 100%;
  height: 80%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.content-timeline-container {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: flex-end;
  gap: 4px;
  position: relative;
}

.connection-svg {
  position: absolute;
  top: 0;
  left: 0;
  pointer-events: none;
  z-index: 5;
}

.content-block {
  height: 100%;
  background: #f7f7f7;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-start;
  position: relative;
  box-shadow: 0 2px 6px rgba(0,0,0,0.04);
  border: 1px solid #e0c3a0;
  min-width: 0; /* 防止内容溢出 */
  overflow: visible;
}

.block-title {
  width: 100%;
  text-align: center;
  font-weight: bold;
  font-size: 14px;
  color: #8B5E3C;
  margin-top: 8px;
  margin-bottom: 4px;
}

.slide-imgs-wrapper {
  width: 100%;
  overflow: visible;
  padding-bottom: 4px;
  position: relative;
}
.slide-imgs-scroll {
  display: flex;
  flex-direction: row;
  gap: 4px;
  justify-content: center;
  align-items: center;
}
.slide-img {
  height: 48px;
  border-radius: 6px;
  border: 1px solid #e0c3a0;
  background: #fff;
  object-fit: contain;
  transition: transform 0.2s cubic-bezier(.4,2,.6,1), z-index 0s;
  cursor: pointer;
  z-index: 1;
}
.slide-img:hover {
  transform: scale(3);
  z-index: 10;
  box-shadow: 0 4px 16px rgba(0,0,0,0.18);
}

.children-bar {
  width: 92%;
  display: flex;
  flex-direction: row;
  align-items: flex-end;
  position: absolute;
  left: 4%;
  bottom: 6px;
  height: 15%;
  z-index: 3;
  overflow: visible;
}
.child-block {
  transition: box-shadow 0.2s, border 0.2s;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
  margin-bottom: 0;
  white-space: nowrap;
  text-overflow: ellipsis;
  overflow: visible;
  position: relative;
  z-index: 1;
}

.type-icon {
  position: absolute;
  top: 0px;
  left: 0px;
  width: 12px;
  height: 12px;
  border-radius: 2px;
  padding: 1px;
  
  z-index: 2;
  object-fit: contain;
}
.child-label {
  width: 100%;
  text-align: center;
  font-size: 10px;
  font-weight: 500;
  line-height: 1.2;
  position: relative;
  overflow: visible;
}
.blank-child {
  background: #f7f7f7 !important;
  border-style: dashed !important;
  border-color: #e0c3a0 !important;
}

.custom-tooltip {
  position: fixed;
  z-index: 9999;
  background: #222;
  color: #fff;
  padding: 6px 14px;
  border-radius: 6px;
  font-size: 13px;
  pointer-events: none;
  white-space: pre-line;
  max-width: 320px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.18);
  opacity: 0.96;
}
.slide-item {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
}


.marker-line-container {
  position: absolute;
  top: 188%;
  display: flex;
  flex-direction: column;
  align-items: center;
  pointer-events: none;
  min-width: 48px;
  width: 85%;
  z-index: 2;
}

.marker-line {
  width: 85%;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-bottom: 0px;
  min-height: 40px;
  position: relative;
  border: 1px solid #bfa76a;
  border-radius: 8px;
}



.content-icons-row {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 2px;
  margin: 0 auto;
  margin-top: 8px;
  overflow: hidden;
  flex-wrap: nowrap;
  min-width: 0;
  width: 100%;
}



.content-icon-wrapper {
  flex: 1 1 16px;
  min-width: 12px;
  max-width: 18px;
  height: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.content-icon {
  width: 100%;
  height: 100%;
  border-radius: 3px;
  background: white;
  padding: 1px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  transition: transform 0.2s ease;
  object-fit: contain;
  position: relative;
  z-index: 1;
}

.content-icon:hover {
  transform: scale(1.2);
}



.content-icon.highlighted {
  transform: scale(1.3);
  box-shadow: 0 8px 16px -4px rgba(191, 167, 106, 0.8); /* 只在下方有阴影 */
  border: 2px solid #bfa76a;
  z-index: 10;
}

.child-block.highlighted {
  box-shadow: 0 0 8px rgba(191, 167, 106, 0.6);
  border: 2px solid #bfa76a;
}

.dashed-line {
  position: absolute;
  width: 2px;
  height: 40px;
  border-left: 2px dashed #bfa76a;
  z-index: 2;
  pointer-events: none;
}

.dashed-line.left {
  left: 22px;
  bottom: 0;
  transform: translateY(100%) rotate(-30deg);
  transform-origin: bottom left;
}

.dashed-line.right {
  right: 21px;
  bottom: 0;
  transform: translateY(100%) rotate(30deg);
  transform-origin: bottom right;
}

/* 为每个icon添加连接线 */
.content-icon {
  position: relative;
}

.content-icon::after {
  content: '';
  position: absolute;
  width: 2px;
  height: 60px;
  background: linear-gradient(to bottom, transparent, #bfa76a);
  left: 50%;
  top: 100%;
  transform: translateX(-50%);
  opacity: 0.3;
  transition: opacity 0.3s ease;
  z-index: 1;
}

.content-icon.highlighted::after {
  opacity: 1;
  background: linear-gradient(to bottom, #bfa76a, #8B5E3C);
  box-shadow: 0 0 4px rgba(191, 167, 106, 0.6);
}
</style> 