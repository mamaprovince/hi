<script setup>
// 总览仪表盘
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useSystemStore } from '@/stores/system'

const router = useRouter()
const systemStore = useSystemStore()

const stats = computed(() => systemStore.stats || {})
const info = computed(() => systemStore.info || {})

onMounted(() => {
  systemStore.refresh()
})

const cards = computed(() => [
  { label: '岗位库', value: stats.value.job_total || 0, suffix: '条', to: '/jobs' },
  { label: '匹配记录', value: stats.value.match_total || 0, suffix: '条', to: '/match' },
  { label: '简历版本', value: stats.value.resume_total || 0, suffix: '份', to: '/resume' },
  { label: '大模型调用', value: stats.value.llm_call_total || 0, suffix: '次', to: '/prompt' },
])

const guides = [
  { step: '01', title: '完善求职画像', desc: '粘贴自述或填写表单，由大模型解析为结构化画像。', to: '/profile' },
  { step: '02', title: '采集 / 录入岗位', desc: '一键加载示例岗位，或抓取公开岗位详情页。', to: '/jobs' },
  { step: '03', title: '执行智能匹配', desc: '规则评分 + 大模型语义重排，输出匹配度与差距。', to: '/match' },
  { step: '04', title: '生成定制简历', desc: '针对目标岗位生成结构化简历，一键导出 Word。', to: '/resume' },
]
</script>

<template>
  <div class="bdyh-page">
    <div class="hero">
      <div>
        <h2 class="hero-title">智能求职分析工作台</h2>
        <p class="hero-desc">
          基于大语言模型的中文求职分析系统：解析画像、采集岗位、智能匹配、定制简历。
        </p>
      </div>
      <div class="hero-status">
        <div>大模型提供方：<b>{{ info.llm?.provider || '-' }}</b></div>
        <div>模型：<b>{{ info.llm?.model || '-' }}</b></div>
        <div>
          状态：
          <el-tag :type="info.llm?.configured ? 'success' : 'warning'" effect="plain" size="small">
            {{ info.llm?.configured ? '已配置' : '未配置 API Key' }}
          </el-tag>
        </div>
      </div>
    </div>

    <el-row :gutter="16" class="stats-row">
      <el-col v-for="c in cards" :key="c.label" :span="6">
        <div class="stat-card" @click="router.push(c.to)">
          <div class="stat-label">{{ c.label }}</div>
          <div class="stat-value">{{ c.value }}<span class="stat-suffix">{{ c.suffix }}</span></div>
        </div>
      </el-col>
    </el-row>

    <div class="bdyh-card">
      <div class="bdyh-section-title">使用指引</div>
      <el-row :gutter="16">
        <el-col v-for="g in guides" :key="g.step" :span="6">
          <div class="guide-card" @click="router.push(g.to)">
            <div class="guide-step">{{ g.step }}</div>
            <div class="guide-title">{{ g.title }}</div>
            <div class="guide-desc">{{ g.desc }}</div>
          </div>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<style scoped>
.hero {
  background: linear-gradient(135deg, #1f6feb 0%, #0e3c84 100%);
  color: #fff;
  border-radius: 10px;
  padding: 24px 28px;
  margin-bottom: 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.hero-title {
  margin: 0 0 6px 0;
  font-size: 22px;
  font-weight: 600;
}

.hero-desc {
  margin: 0;
  color: #d9e4f8;
  font-size: 14px;
}

.hero-status {
  text-align: right;
  font-size: 13px;
  color: #d9e4f8;
  line-height: 22px;
}

.stats-row {
  margin-bottom: 16px;
}

.stat-card {
  background: #fff;
  border: 1px solid var(--bdyh-border);
  border-radius: 8px;
  padding: 18px 20px;
  cursor: pointer;
  transition: transform 0.15s, box-shadow 0.15s, border-color 0.15s;
}

.stat-card:hover {
  border-color: var(--bdyh-primary);
  box-shadow: 0 4px 14px rgba(31, 111, 235, 0.12);
  transform: translateY(-1px);
}

.stat-label {
  color: var(--bdyh-text-secondary);
  font-size: 13px;
}

.stat-value {
  font-size: 26px;
  font-weight: 700;
  color: var(--bdyh-text);
  margin-top: 4px;
}

.stat-suffix {
  font-size: 13px;
  color: var(--bdyh-text-secondary);
  margin-left: 4px;
  font-weight: 400;
}

.guide-card {
  border: 1px solid var(--bdyh-border);
  border-radius: 8px;
  padding: 16px;
  height: 132px;
  cursor: pointer;
  transition: all 0.15s;
}

.guide-card:hover {
  border-color: var(--bdyh-primary);
  background: #f7faff;
}

.guide-step {
  color: var(--bdyh-primary);
  font-weight: 700;
  font-size: 13px;
  letter-spacing: 1px;
}

.guide-title {
  font-size: 15px;
  font-weight: 600;
  margin: 6px 0;
}

.guide-desc {
  color: var(--bdyh-text-secondary);
  font-size: 13px;
  line-height: 18px;
}
</style>
