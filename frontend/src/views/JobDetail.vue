<script setup>
// 岗位详情
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { fetchJobDetail, parseJob } from '@/api/job'
import { generateResume } from '@/api/resume'

const route = useRoute()
const router = useRouter()
const job = ref(null)
const loading = ref(false)
const parsing = ref(false)
const generating = ref(false)

async function load() {
  loading.value = true
  try {
    job.value = await fetchJobDetail(route.params.id)
  } finally {
    loading.value = false
  }
}

async function onParse() {
  parsing.value = true
  try {
    await parseJob(route.params.id)
    ElMessage.success('LLM 抽取完成')
    load()
  } finally {
    parsing.value = false
  }
}

async function onGenerateResume() {
  generating.value = true
  try {
    const r = await generateResume(Number(route.params.id))
    ElMessage.success(`已生成简历：${r.title}`)
    router.push('/resume')
  } finally {
    generating.value = false
  }
}

function splitTags(s) {
  return (s || '').split(',').map((x) => x.trim()).filter(Boolean)
}

onMounted(load)
</script>

<template>
  <div class="bdyh-page" v-loading="loading">
    <div v-if="job" class="bdyh-card">
      <div class="bdyh-flex-between">
        <div>
          <h2 style="margin: 0">{{ job.title }}</h2>
          <div class="bdyh-meta" style="margin-top: 6px">
            {{ job.company || '-' }} · {{ job.city || '-' }} · {{ job.industry || '-' }}
          </div>
        </div>
        <div>
          <el-button @click="router.back()">返回</el-button>
          <el-button :loading="parsing" @click="onParse">LLM 抽取特征</el-button>
          <el-button type="primary" :loading="generating" @click="onGenerateResume">为该岗位生成简历</el-button>
        </div>
      </div>
      <el-divider />

      <el-descriptions :column="3" border>
        <el-descriptions-item label="薪资">{{ job.salary || '面议' }}</el-descriptions-item>
        <el-descriptions-item label="经验要求">{{ job.experience || '不限' }}</el-descriptions-item>
        <el-descriptions-item label="学历要求">{{ job.degree || '不限' }}</el-descriptions-item>
        <el-descriptions-item label="工作类型">{{ job.job_type || '-' }}</el-descriptions-item>
        <el-descriptions-item label="数据来源">{{ job.source || '-' }}</el-descriptions-item>
        <el-descriptions-item label="发布时间">{{ job.posted_at || '-' }}</el-descriptions-item>
      </el-descriptions>

      <div class="bdyh-section-title" style="margin-top: 16px">关键词与技能</div>
      <div>
        <span class="bdyh-meta">技能：</span>
        <span v-for="t in splitTags(job.skills)" :key="'s'+t" class="bdyh-tag-strip">{{ t }}</span>
        <span v-if="!splitTags(job.skills).length" class="bdyh-meta">未提取</span>
      </div>
      <div style="margin-top: 6px">
        <span class="bdyh-meta">关键词：</span>
        <span v-for="t in splitTags(job.keywords)" :key="'k'+t" class="bdyh-tag-strip">{{ t }}</span>
        <span v-if="!splitTags(job.keywords).length" class="bdyh-meta">未提取</span>
      </div>

      <div class="bdyh-section-title" style="margin-top: 16px">岗位描述</div>
      <div class="job-text">{{ job.description || '暂无' }}</div>

      <div class="bdyh-section-title" style="margin-top: 12px">岗位职责</div>
      <div class="job-text">{{ job.responsibilities || '暂无' }}</div>

      <div class="bdyh-section-title" style="margin-top: 12px">任职要求</div>
      <div class="job-text">{{ job.requirements || '暂无' }}</div>
    </div>
  </div>
</template>

<style scoped>
.job-text {
  white-space: pre-wrap;
  line-height: 1.7;
  color: #374151;
}
</style>
