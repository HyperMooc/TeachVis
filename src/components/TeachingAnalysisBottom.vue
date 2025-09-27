<template>
  <div class="teaching-analysis-bottom">
    <div class="donut-wrap">
      <div ref="donutRoot" class="donut-canvas"></div>
      <div class="donut-center" :style="{ width: centerWidthPxStr, transform: centerTransform }">
        <div class="center-block">
          <div class="row-inline">
            <div class="stack-bar">
              <div class="bar theory" :style="{ width: theoryPercentStr }">
                <span class="bar-label">{{ theoryPercentStr }}</span>
              </div>
              <div class="bar practice" :style="{ width: practicePercentStr }">
                <span class="bar-label">{{ practicePercentStr }}</span>
              </div>
              <div class="divider" :style="{ left: theoryPercentStr }"></div>
            </div>
          </div>
          <div class="row-inline">
            <div class="progress-bar">
              <div class="progress-fill" :style="{ width: completionStr }">
                <span class="progress-label">{{ completionStr }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import * as d3 from 'd3'
import content from '../data/content/content_llm.json'
import studentRaw from '../data/content/student.json'

export default {
  name: 'TeachingAnalysisBottom',
  data() {
    const { theorySeconds, practiceSeconds } = computeDurationsFromContent(content)
    const total = theorySeconds + practiceSeconds
    const theoryRatio = total > 0 ? theorySeconds / total : 0
    const practiceRatio = total > 0 ? practiceSeconds / total : 0
    return {
      theorySeconds,
      practiceSeconds,
      theoryRatio,
      practiceRatio,
      completionRatio: 0.85,
      resizeHandler: null,
      majorDist: computeMajorDistribution(studentRaw.students),
      centerWidthPx: 220,
      centerShiftPx: -50
    }
  },
  computed: {
    theoryPercentStr() {
      return `${Math.round(this.theoryRatio * 100)}%`
    },
    practicePercentStr() {
      return `${Math.round(this.practiceRatio * 100)}%`
    },
    completionStr() {
      return `${Math.round(this.completionRatio * 100)}%`
    },
    centerWidthPxStr() {
      return `${this.centerWidthPx}px`
    },
    centerTransform() {
      return `translate(calc(-50% + ${this.centerShiftPx}px), -50%)`
    }
  },
  mounted() {
    this.drawDonut()
    this.resizeHandler = () => this.drawDonut()
    window.addEventListener('resize', this.resizeHandler)
  },
  beforeUnmount() {
    window.removeEventListener('resize', this.resizeHandler)
  },
  methods: {
    drawDonut() {
      const container = this.$refs.donutRoot
      if (!container) return
      while (container.firstChild) container.removeChild(container.firstChild)

      let { width: cw, height: ch } = container.getBoundingClientRect()
      if (cw < 10 || ch < 10) {
        const parent = container.parentElement || container.closest('.donut-wrap')
        if (parent) {
          const pb = parent.getBoundingClientRect()
          if (pb.width > 10) cw = pb.width
          if (pb.height > 10) ch = pb.height
        }
      }
      if (cw < 10) cw = 320
      if (ch < 10) ch = 280

      const size = Math.floor(Math.min(cw, ch) * 0.9)
      const width = Math.floor(cw)
      const height = Math.floor(ch)

      const outerRadius = Math.max(60, Math.floor(size / 2))
      const innerRadius = Math.floor(outerRadius * 0.7) // 稍减小厚度，留更大中心

      // 中心内容宽度：更短（内径直径的 55%）
      const maxCenter = Math.floor(innerRadius * 2 * 0.55)
      this.centerWidthPx = Math.max(160, Math.min(360, maxCenter))

      const svg = d3.select(container)
        .append('svg')
        .attr('width', width)
        .attr('height', height)

      const g = svg.append('g')
        .attr('transform', `translate(${width / 2 - 50},${height / 2})`)

      const color = d3.scaleOrdinal()
        .domain(this.majorDist.map(d => d.major))
        .range(['#6f95cf', '#9ec1e6', '#6ab0a6', '#f0b39b', '#cda2e1', '#f6c85f', '#9b9b9b'])

      const pie = d3.pie().value(d => d.count).sort(null)
      const arc = d3.arc().innerRadius(innerRadius).outerRadius(outerRadius)
      const arcLabel = d3.arc()
        .innerRadius((innerRadius + outerRadius) / 2)
        .outerRadius((innerRadius + outerRadius) / 2)

      g.selectAll('path')
        .data(pie(this.majorDist))
        .enter()
        .append('path')
        .attr('d', arc)
        .attr('fill', d => color(d.data.major))
        .attr('stroke', '#fff')
        .attr('stroke-width', 1)

      // 百分比标注（小于5%则隐藏以避免重叠）
      const total = d3.sum(this.majorDist, d => d.count) || 1
      g.selectAll('text.slice-label')
        .data(pie(this.majorDist))
        .enter()
        .append('text')
        .attr('class', 'slice-label')
        .attr('transform', d => {
          const [x, y] = arcLabel.centroid(d)
          return `translate(${x},${y})`
        })
        .attr('text-anchor', 'middle')
        .attr('dominant-baseline', 'middle')
        .attr('fill', '#333')
        .attr('font-size', 10)
        .attr('font-weight', 600)
        .text(d => {
          const pct = Math.round((d.data.count / total) * 100)
          return pct >= 5 ? `${pct}%` : ''
        })

      // 组合图注：专业 + 课程与视频
      const legend = svg.append('g').attr('transform', `translate(${Math.max(0, width - 110)},${20})`)
      const leg = legend.selectAll('.leg')
        .data(this.majorDist)
        .enter()
        .append('g')
        .attr('class', 'leg')
        .attr('transform', (d, i) => `translate(0,${i * 16})`)
      leg.append('rect').attr('width', 10).attr('height', 10).attr('fill', d => color(d.major)).attr('stroke', '#000').attr('stroke-width', 0.5)
      leg.append('text').attr('x', 14).attr('y', 9).attr('font-size', 10).text(d => d.major)

      const offsetY = this.majorDist.length * 16 + 8
      const imgLegend = legend.append('g').attr('transform', `translate(0,${offsetY})`)
      const items = [
        { label: 'Theory', href: '/src/imgs/theory.png' },
        { label: 'Practice', href: '/src/imgs/practice.png' },
        { label: 'Completion', href: '/src/imgs/completion.png' }
      ]
      const ig = imgLegend.selectAll('.ileg')
        .data(items)
        .enter()
        .append('g')
        .attr('class', 'ileg')
        .attr('transform', (d, i) => `translate(0,${i * 18})`)
      ig.append('image').attr('href', d => d.href).attr('width', 12).attr('height', 12).attr('y', -2)
      ig.append('text').attr('x', 16).attr('y', 8).attr('font-size', 10).text(d => d.label)
    }
  }
}

function computeDurationsFromContent(sections) {
  let theorySeconds = 0
  let practiceSeconds = 0
  if (!Array.isArray(sections)) return { theorySeconds, practiceSeconds }
  for (const section of sections) {
    if (!section || !Array.isArray(section.children)) continue
    for (const child of section.children) {
      if (!child || typeof child.startTime !== 'number' || typeof child.endTime !== 'number') continue
      const duration = Math.max(0, child.endTime - child.startTime)
      if (child.type === 'theory') theorySeconds += duration
      if (child.type === 'practice') practiceSeconds += duration
    }
  }
  return { theorySeconds, practiceSeconds }
}

function computeMajorDistribution(students) {
  const map = new Map()
  if (Array.isArray(students)) {
    for (const s of students) {
      const m = s.major || 'Unknown'
      map.set(m, (map.get(m) || 0) + 1)
    }
  }
  const arr = Array.from(map.entries()).map(([major, count]) => ({ major, count }))
  arr.sort((a, b) => b.count - a.count)
  return arr
}
</script>

<style scoped>
.teaching-analysis-bottom {
  border: 1px dashed rgba(128, 128, 128, 0.3);
  border-radius: 12px;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
}

.donut-wrap {
  position: relative;
  width: 100%;
  height: 100%;
}

.donut-canvas {
  width: 100%;
  height: 100%;
  min-height: 240px;
}

.donut-center {
  position: absolute;
  left: 50%;
  top: 50%;
  max-width: 480px;
}

.center-block {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.row-inline {
  width: 66%;
  display: flex;
  align-items: center;
  gap: 6px;
}

/* 缩小高度，改善宽高比 */
.stack-bar {
  flex: 1;
  height: 18px;
  background: #f0f3f7;
  border-radius: 999px;
  overflow: hidden;
  position: relative;
  display: flex;
}

.bar {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 4px;
  color: #fff;
  font-size: 11px;
  font-weight: 600;
  transition: width 0.3s ease;
}

.bar.theory {
  background: #669b8f;
}

.bar.practice {
  background: #7a93b4;
}

.bar-label {
  mix-blend-mode: normal;
}

.divider {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 0;
  border-left: 2px dashed rgba(255, 255, 255, 0.9);
  pointer-events: none;
}

/* 完成度条更矮 */
.progress-bar {
  flex: 1;
  height: 14px;
  background: #eef2f7;
  border-radius: 999px;
  position: relative;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #5b8def, #7fb3ff);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 700;
  font-size: 11px;
}

.progress-label {
  mix-blend-mode: normal;
}
</style>
