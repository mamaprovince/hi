<script setup>
// 智能匹配
import { ref, reactive, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { runMatch } from '@/api/match'
import { generateResume } from '@/api/resume'

const router = useRouter()

const form = reactive({
  top_k: 10,
  use_llm_rerank: true,
  keyword: '',
  city: '',
})
const matching = ref(false)
const result = ref(null)
const generating = ref(false)

async function onMatch() {
  matching.value = true
  try {
    result.value = await runMatch(form)
    ElMessage.success('匹配完成')
  } finally {
    matching.value = false
  }
}

async function onGenerate(jobId) {
  generating.value = true
  try {
    const r = await generateResume(jobId)
    ElMessage.success(`已为该岗位生成简历：${r.title}`)
    router.push('/resume')
  } finally {
    generating.value = false
  }
}

function scoreClass(s) {
  if (s >= 80) return 'bdyh-score-high'
  if (s >= 60) return 'bdyh-score-mid'
  return 'bdyh-score-low'
}

function tagsOf(s) {
  return (s || '').split(',').map((x) => x.trim()).filter(Boolean).slice(0, 6)
}

const dimensions = [
  { key: 'skill_score', label: '技能' },
  { key: 'experience_score', label: '经验' },
  { key: 'degree_score', label: '学历' },
  { key: 'intent_score', label: '意向' },
  { key: 'keyword_score', label: '关键词' },
]
</script>

<template>
  <div class="bdyh-page">
    <div class="bdyh-card">
      <h3 class="bdyh-page-title">智能匹配</h3>
      <p class="bdyh-page-desc">规则评分 + 大模型语义重排，输出 Top-K 岗位的匹配度、推荐理由与能力差距。</p>

      <div class="match-form">
        <span>取 Top</span>
        <el-input-number v-model="form.top_k" :min="1" :max="30" />
        <el-input v-model="form.keyword" placeholder="过滤关键词（可选）" clearable style="width: 200px" />
        <el-input v-model="form.city" placeholder="过滤城市（可选）" clearable style="width: 140px" />
        <el-checkbox v-model="form.use_llm_rerank">启用大模型重排</el-checkbox>
        <el-button type="primary" :loading="matching" @click="onMatch">开始匹配</el-button>
      </div>
    </div>

    <div v-if="result" class="bdyh-card">
      <div class="bdyh-flex-between">
        <div class="bdyh-section-title" style="margin: 0">匹配结果（共 {{ result.results.length }} 条）</div>
        <span class="bdyh-meta">批次：{{ result.match_round }} · 重排：{{ result.use_llm_rerank ? '已启用' : '已关闭' }}</span>
      </div>

      <div v-if="!result.results.length" class="bdyh-empty">无匹配结果，请检查岗位库与画像。</div>

      <div v-for="r in result.results" :key="r.job.id" class="match-item">
        <div class="bdyh-flex-between">
          <div>
            <div class="match-title">
              <el-tag size="small" type="info" effect="plain">#{{ r.rank }}</el-tag>
              <router-link :to="`/jobs/${r.job.id}`" class="match-title-link">{{ r.job.title }}</router-link>
              <span class="bdyh-meta" style="margin-left: 8px">{{ r.job.company || '-' }} · {{ r.job.city || '-' }} · {{ r.job.salary || '面议' }}</span>
            </div>
            <div class="match-tags">
              <span v-for="t in tagsOf(r.job.skills)" :key="'s'+t" class="bdyh-tag-strip">{{ t }}</span>
            </div>
          </div>
          <div class="match-score">
            <div class="score-main" :class="scoreClass(r.final_score)">{{ r.final_score?.toFixed?.(1) ?? r.final_score }}</div>
            <div class="bdyh-meta">综合分 / 100</div>
          </div>
        </div>

        <div class="match-dims">
          <div v-for="d in dimensions" :key="d.key" class="dim-item">
            <span class="dim-label">{{ d.label }}</span>
            <el-progress
              :percentage="Math.round(r.scores[d.key] || 0)"
              :stroke-width="6"
              :show-text="false"
              style="width: 130px"
            />
            <span class="dim-value">{{ Math.round(r.scores[d.key] || 0) }}</span>
          </div>
          <div v-if="r.llm_score !== null && r.llm_score !== undefined" class="dim-item">
            <span class="dim-label">大模型</span>
            <el-progress :percentage="Math.round(r.llm_score)" :stroke-width="6" :show-text="false" style="width: 130px" />
            <span class="dim-value">{{ Math.round(r.llm_score) }}</span>
          </div>
        </div>

        <el-row :gutter="16" class="match-reason" v-if="r.reason || r.gaps || r.tips">
          <el-col :span="8">
            <div class="reason-block">
              <div class="reason-title">推荐理由</div>
              <div class="reason-text">{{ r.reason || '-' }}</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="reason-block">
              <div class="reason-title">能力差距</div>
              <div class="reason-text">{{ r.gaps || '-' }}</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="reason-block">
              <div class="reason-title">优化建议</div>
              <div class="reason-text">{{ r.tips || '-' }}</div>
            </div>
          </el-col>
        </el-row>

        <div class="match-actions">
          <el-button size="small" @click="router.push(`/jobs/${r.job.id}`)">查看岗位</el-button>
          <el-button type="primary" size="small" :loading="generating" @click="onGenerate(r.job.id)">为该岗位生成简历</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.match-form {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.match-item {
  border: 1px solid var(--bdyh-border);
  border-radius: 8px;
  padding: 14px 16px;
  margin-bottom: 12px;
}
.match-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 600;
}
.match-title-link {
  color: var(--bdyh-text);
}
.match-title-link:hover {
  color: var(--bdyh-primary);
}
.match-tags {
  margin-top: 6px;
}
.match-score {
  text-align: right;
  min-width: 90px;
}
.score-main {
  font-size: 28px;
  font-weight: 700;
  line-height: 32px;
}
.match-dims {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin-top: 10px;
}
.dim-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
}
.dim-label {
  color: var(--bdyh-text-secondary);
  min-width: 36px;
}
.dim-value {
  color: var(--bdyh-text);
  min-width: 28px;
  text-align: right;
}
.match-reason {
  margin-top: 12px;
}
.reason-block {
  background: #f9fafc;
  border-left: 3px solid var(--bdyh-primary);
  padding: 8px 12px;
  border-radius: 4px;
  height: 100%;
}
.reason-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--bdyh-primary-dark);
  margin-bottom: 4px;
}
.reason-text {
  font-size: 13px;
  line-height: 1.6;
  color: #374151;
  white-space: pre-wrap;
}
.match-actions {
  margin-top: 10px;
  text-align: right;
}
</style>
