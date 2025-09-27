<template>
  <div class="teaching-analysis-top">
    <div class="panel">
      <div ref="chartA" class="chart-root"></div>
    </div>
    <div class="panel">
      <div ref="chartB" class="chart-root"></div>
    </div>
  </div>
  
</template>

<script>
import * as d3 from 'd3'
import studentRaw from '../data/content/student.json'
import ceqRaw from '../data/content/ceq.json'

export default {
  name: 'TeachingAnalysisTop',
  data() {
    return {
      aggregatedStats: [],
      resizeHandler: null,
      uniqueId: `hatch-${Math.random().toString(36).slice(2)}`
    }
  },
  mounted() {
    this.aggregatedStats = this.computeStatsByMajor(studentRaw.students)
    this.drawChart()
    this.resizeHandler = () => {
      this.drawChart()
    }
    window.addEventListener('resize', this.resizeHandler)
  },
  beforeUnmount() {
    window.removeEventListener('resize', this.resizeHandler)
  },
  methods: {
    computeStatsByMajor(students) {
      const majorToScores = new Map()
      for (const student of students) {
        const list = majorToScores.get(student.major) || []
        list.push(student.quiz_score)
        majorToScores.set(student.major, list)
      }
      const result = []
      for (const [major, scores] of majorToScores.entries()) {
        const mean = d3.mean(scores) ?? 0
        const variance = d3.mean(scores.map(s => (s - mean) * (s - mean))) ?? 0
        const std = Math.sqrt(variance)
        result.push({ major, mean, std })
      }
      // 按专业名称排序，便于阅读
      result.sort((a, b) => a.major.localeCompare(b.major))
      return result
    },
    clearNode(el) {
      if (!el) return
      while (el.firstChild) el.removeChild(el.firstChild)
    },
    drawChart() {
      this.drawChartA()
      this.drawChartB()
    },
    drawChartA() {
      const container = this.$refs.chartA
      if (!container) return
      this.clearNode(container)

      const { width: containerWidth, height: containerHeight } = container.getBoundingClientRect()
      const width = Math.max(320, Math.floor(containerWidth))

      const margin = { top: 12, right: 70, bottom: 28, left: 70 }
      const n = this.aggregatedStats.length
      const innerHeight = Math.max(0, Math.floor(containerHeight) - margin.top - margin.bottom)
      const height = innerHeight + margin.top + margin.bottom

      const svg = d3.select(container)
        .append('svg')
        .attr('width', width)
        .attr('height', height)

      const defs = svg.append('defs')
      const hatchId = `${this.uniqueId}-a`
      const pattern = defs.append('pattern')
        .attr('id', hatchId)
        .attr('patternUnits', 'userSpaceOnUse')
        .attr('width', 8)
        .attr('height', 8)

      pattern.append('rect')
        .attr('width', 8)
        .attr('height', 8)
        .attr('fill', '#bcd2ee')

      pattern.append('path')
        .attr('d', 'M0,8 l8,-8 M-2,2 l4,-4 M6,10 l4,-4')
        .attr('stroke', '#8fb1dd')
        .attr('stroke-width', 1)

      const chart = svg.append('g')
        .attr('transform', `translate(${margin.left},${margin.top})`)

      // 动态内间距：减小间距以增粗柱体
      const computePaddingInner = (count) => {
        if (count <= 6) return 0.12
        if (count <= 12) return 0.12
        return 0.1
      }
      const paddingInner = computePaddingInner(n)
      const y = d3.scaleBand()
        .domain(this.aggregatedStats.map(d => d.major))
        .range([0, innerHeight])
        .paddingInner(paddingInner)
        .paddingOuter(0.08)

      const maxX = d3.max(this.aggregatedStats, d => d.mean + d.std) ?? 100
      const x = d3.scaleLinear()
        .domain([0, Math.max(100, Math.ceil(maxX / 10) * 10)])
        .range([0, width - margin.left - margin.right])

      const yAxis = chart.append('g').call(d3.axisLeft(y))
      const maxChars = 14
      yAxis.selectAll('text')
        .each(function(d) {
          const full = d
          let truncated = full
          if (typeof full === 'string' && full.length > maxChars) {
            const cut = full.lastIndexOf(' ', maxChars - 1)
            if (cut > 0) truncated = full.slice(0, cut) + '…'
          }
          const sel = d3.select(this)
          sel.text(truncated)
          sel.selectAll('title').remove()
          sel.append('title').text(full)
        })

      chart.append('g')
        .attr('transform', `translate(0,${innerHeight})`)
        .call(d3.axisBottom(x).ticks(6))

      // 使用 scaleBand 的 bandwidth，条形自动压缩以适配容器高度
      chart.selectAll('.bar-mean-h')
        .data(this.aggregatedStats)
        .enter()
        .append('rect')
        .attr('class', 'bar-mean-h')
        .attr('x', 0)
        .attr('y', d => y(d.major))
        .attr('width', d => x(d.mean))
        .attr('height', () => y.bandwidth())
        .attr('fill', '#4682b4')
        .attr('stroke', '#000')
        .attr('stroke-width', 1)

      chart.selectAll('.bar-std-h')
        .data(this.aggregatedStats)
        .enter()
        .append('rect')
        .attr('class', 'bar-std-h')
        .attr('y', d => y(d.major))
        .attr('height', () => y.bandwidth())
        .attr('x', d => x(Math.max(0, d.mean - d.std)))
        .attr('width', d => Math.max(0, x(Math.min(x.domain()[1], d.mean + d.std)) - x(Math.max(0, d.mean - d.std))))
        .attr('fill', `url(#${hatchId})`)
        .attr('fill-opacity', 0.5)
        .attr('stroke', '#000')
        .attr('stroke-width', 1)

      // 右侧纵向图注（放在右侧外边距区域）
      const legendA = svg.append('g')
        .attr('transform', `translate(${width - margin.right + 8},${margin.top})`)

      const lA1 = legendA.append('g').attr('transform', 'translate(0,30)')
      lA1.append('rect').attr('width', 14).attr('height', 14).attr('fill', '#4682b4').attr('stroke', '#000')
      lA1.append('text').attr('x', 18).attr('y', 11).attr('font-size', 12).text('Mean')

      const lA2 = legendA.append('g').attr('transform', 'translate(0,50)')
      lA2.append('rect').attr('width', 14).attr('height', 14).attr('fill', `url(#${hatchId})`).attr('stroke', '#000')
      lA2.append('text').attr('x', 18).attr('y', 11).attr('font-size', 12).text('STD (±)')
    },
    drawChartB() {
      const container = this.$refs.chartB
      if (!container) return
      this.clearNode(container)

      // 基于CEQ生成每个指标的 1..5 百分比分布
      const students = Array.isArray(ceqRaw.students) ? ceqRaw.students : []
      const first = students[0] || {}
      const indicators = Object.keys(first).filter(k => k !== 'id')
      const total = students.length || 1
      const data = indicators.map(ind => {
        let c1 = 0, c2 = 0, c3 = 0, c4 = 0, c5 = 0
        for (const s of students) {
          const v = Number(s[ind])
          if (v === 1) c1++
          else if (v === 2) c2++
          else if (v === 3) c3++
          else if (v === 4) c4++
          else if (v === 5) c5++
        }
        return {
          name: ind,
          p1: (c1 / total) * 100,
          p2: (c2 / total) * 100,
          p3: (c3 / total) * 100,
          p4: (c4 / total) * 100,
          p5: (c5 / total) * 100
        }
      })

      const { width: containerWidth, height: containerHeight } = container.getBoundingClientRect()
      const width = Math.max(320, Math.floor(containerWidth))

      // 整体右移：增大左边距
      const margin = { top: 12, right: 40, bottom: 28, left: 80 }
      const innerHeight = Math.max(0, Math.floor(containerHeight) - margin.top - margin.bottom)
      const innerWidth = Math.max(0, width - margin.left - margin.right)
      const height = innerHeight + margin.top + margin.bottom

      const svg = d3.select(container)
        .append('svg')
        .attr('width', width)
        .attr('height', height)

      const chart = svg.append('g')
        .attr('transform', `translate(${margin.left},${margin.top})`)

      const paddingInnerB = 0.12
      const y = d3.scaleBand()
        .domain(data.map(d => d.name))
        .range([0, innerHeight])
        .paddingInner(paddingInnerB)
        .paddingOuter(0.08)

      // 分歧型比例尺：-100% 到 +100%
      const x = d3.scaleLinear()
        .domain([-100, 100])
        .range([0, innerWidth])

      // 绘图区边框
      chart.append('rect')
        .attr('x', 0)
        .attr('y', 0)
        .attr('width', innerWidth)
        .attr('height', innerHeight)
        .attr('fill', 'none')
        .attr('stroke', '#cfd8e3')

      // 每20%的纵向网格线（含中心线）
      const gridPercents = d3.range(-100, 120, 20)
      chart.selectAll('.vgrid')
        .data(gridPercents)
        .enter()
        .append('line')
        .attr('class', 'vgrid')
        .attr('x1', p => x(p))
        .attr('x2', p => x(p))
        .attr('y1', 0)
        .attr('y2', innerHeight)
        .attr('stroke', p => (p === 0 ? '#9aa9be' : '#e8eef6'))
        .attr('stroke-width', p => (p === 0 ? 1.2 : 1))
        .attr('shape-rendering', 'crispEdges')

      // 纵轴（指标名），空格优先截断，无tick线
      const yAxisB = chart.append('g').call(d3.axisLeft(y).tickSize(0))
      const maxChars = 12
      yAxisB.selectAll('.domain').attr('stroke', 'none')
      yAxisB.selectAll('text')
        .each(function(d) {
          const full = d
          const truncated = typeof full === 'string' && full.length > maxChars ? (full.slice(0, maxChars - 1) + '…') : full
          const sel = d3.select(this)
          sel.text(truncated)
          sel.selectAll('title').remove()
          sel.append('title').text(full)
        })

      // 底部百分比刻度（不显示网格线），并缩小字体
      const xAxis = d3.axisBottom(x)
        .tickValues(d3.range(-100, 120, 20))
        .tickFormat(v => `${Math.abs(v)}%`)
        .tickSize(0)
      const gx = chart.append('g')
        .attr('transform', `translate(0,${innerHeight})`)
        .call(xAxis)
      gx.selectAll('.domain').attr('stroke', 'none')
      gx.selectAll('text').attr('font-size', 8)

      // 颜色配置（五档）
      const c1 = '#d46a6a'
      const c2 = '#f0b39b'
      const c3 = '#f6e59a'
      const c4 = '#9ec1e6'
      const c5 = '#4677c4'

      const row = chart.selectAll('.row')
        .data(data)
        .enter()
        .append('g')
        .attr('class', 'row')
        .attr('transform', d => `translate(0,${y(d.name)})`)

      const xSpan = (startPct, endPct) => Math.max(0, x(endPct) - x(startPct))

      // 计算每行各段的百分比区间，确保互不重叠
      const segments = d => {
        const leftStart = -(d.p1 + d.p2 + d.p3 / 2)
        const p1Start = leftStart
        const p1End = p1Start + d.p1
        const p2Start = p1End
        const p2End = p2Start + d.p2 // = -d.p3/2
        const mStart = -d.p3 / 2
        const mEnd = d.p3 / 2
        const p4Start = mEnd
        const p4End = p4Start + d.p4
        const p5Start = p4End
        const p5End = p5Start + d.p5
        return { p1Start, p1End, p2Start, p2End, mStart, mEnd, p4Start, p4End, p5Start, p5End }
      }

      // 左侧 1
      row.append('rect')
        .attr('x', d => x(segments(d).p1Start))
        .attr('y', 0)
        .attr('width', d => xSpan(segments(d).p1Start, segments(d).p1End))
        .attr('height', y.bandwidth())
        .attr('fill', c1)
        .attr('stroke', '#000')
        .attr('stroke-width', 1)

      // 左侧 2
      row.append('rect')
        .attr('x', d => x(segments(d).p2Start))
        .attr('y', 0)
        .attr('width', d => xSpan(segments(d).p2Start, segments(d).p2End))
        .attr('height', y.bandwidth())
        .attr('fill', c2)
        .attr('stroke', '#000')
        .attr('stroke-width', 1)

      // 中间 3（以 0 为中心）
      row.append('rect')
        .attr('x', d => x(segments(d).mStart))
        .attr('y', 0)
        .attr('width', d => xSpan(segments(d).mStart, segments(d).mEnd))
        .attr('height', y.bandwidth())
        .attr('fill', c3)
        .attr('stroke', '#000')
        .attr('stroke-width', 1)

      // 右侧 4
      row.append('rect')
        .attr('x', d => x(segments(d).p4Start))
        .attr('y', 0)
        .attr('width', d => xSpan(segments(d).p4Start, segments(d).p4End))
        .attr('height', y.bandwidth())
        .attr('fill', c4)
        .attr('stroke', '#000')
        .attr('stroke-width', 1)

      // 右侧 5
      row.append('rect')
        .attr('x', d => x(segments(d).p5Start))
        .attr('y', 0)
        .attr('width', d => xSpan(segments(d).p5Start, segments(d).p5End))
        .attr('height', y.bandwidth())
        .attr('fill', c5)
        .attr('stroke', '#000')
        .attr('stroke-width', 1)

      // 右侧纵向图注（五项）
      const legendB = svg.append('g')
        .attr('transform', `translate(${width - margin.right + 8},${margin.top})`)
      const lgap = 20
      const addLeg = (g, color, label, idx) => {
        const item = g.append('g').attr('transform', `translate(0,${idx * lgap})`)
        item.append('rect').attr('width', 14).attr('height', 14).attr('fill', color).attr('stroke', '#000')
        item.append('text').attr('x', 18).attr('y', 11).attr('font-size', 12).text(label)
      }
      addLeg(legendB, c1, '1', 0)
      addLeg(legendB, c2, '2', 1)
      addLeg(legendB, c3, '3', 2)
      addLeg(legendB, c4, '4', 3)
      addLeg(legendB, c5, '5', 4)
    }
  }
}
</script>

<style scoped>
.teaching-analysis-top {
  border: 1px dashed rgba(128, 128, 128, 0.3);
  border-radius: 12px;
  width: 100%;
  height: 280px; /* 固定高度，内部滚动适配更多数据 */
  display: flex;
  flex-direction: column;
}

.chart-root {
  width: 100%;
  height: 100%;
  overflow: hidden; /* 取消滚动条，严格适配容器 */
}

.panel {
  flex: 1; /* 上下各占一半 */
}

.panel {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.chart-title {
  font-size: 13px;
  color: #333;
  margin: 6px 8px 0 8px;
}
</style>

