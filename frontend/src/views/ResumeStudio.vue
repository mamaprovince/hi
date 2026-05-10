<script setup>
// 简历定制：选择目标岗位 → 生成 → 下载
import { onMounted, ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { fetchJobs } from '@/api/job'
import { generateResume, fetchResumes, buildDownloadUrl } from '@/api/resume'

const jobs = ref([])
const selectedJob = ref(null)
const resumes = ref([])
const generating = ref(false)

async function loadJobs() {
  const data = await fetchJobs({ page: 1, page_size: 100 })
  jobs.value = data?.items || []
}

async function loadResumes() {
  resumes.value = await fetchResumes()
}

async function onGenerate() {
  generating.value = true
  try {
    const r = await generateResume(selectedJob.value || null)
    ElMessage.success(`已生成：${r.title}`)
    loadResumes()
  } finally {
    generating.value = false
  }
}

const selectedJobObj = computed(() =>
  jobs.value.find((j) => j.id === selectedJob.value),
)

const previewContent = (r) => {
  try {
    return JSON.parse(r.content_json || '{}')
  } catch {
    return {}
  }
}

function downloadUrl(id) {
  return buildDownloadUrl(id)
}

onMounted(() => {
  loadJobs()
  loadResumes()
})
</script>

<template>
  <div class="bdyh-page">
    <div class="bdyh-card">
      <h3 class="bdyh-page-title">简历定制</h3>
      <p class="bdyh-page-desc">基于求职画像与目标岗位，由大模型生成结构化简历内容并导出 Word。</p>
      <div class="gen-bar">
        <el-select
          v-model="selectedJob"
          placeholder="选择目标岗位（可空：通用简历）"
          filterable
          clearable
          style="width: 360px"
        >
          <el-option
            v-for="j in jobs"
            :key="j.id"
            :label="`${j.title} · ${j.company || ''} · ${j.city || ''}`"
            :value="j.id"
          />
        </el-select>
        <el-button type="primary" :loading="generating" @click="onGenerate">生成简历</el-button>
        <span v-if="selectedJobObj" class="bdyh-meta">
          目标：{{ selectedJobObj.title }} · {{ selectedJobObj.salary || '面议' }}
        </span>
      </div>
    </div>

    <div class="bdyh-card">
      <div class="bdyh-section-title">历史简历</div>
      <div v-if="!resumes.length" class="bdyh-empty">暂无简历，请上方选择岗位生成。</div>

      <el-row :gutter="16">
        <el-col v-for="r in resumes" :key="r.id" :span="12">
          <div class="resume-card">
            <div class="bdyh-flex-between">
              <div class="resume-title">{{ r.title || '简历' }}</div>
              <a :href="downloadUrl(r.id)" target="_blank" class="dl-link">
                <el-button size="small" type="primary">下载 Word</el-button>
              </a>
            </div>
            <div class="bdyh-meta" style="margin-top: 4px">
              生成时间 {{ r.created_at }} · 文件 {{ r.file_path }}
            </div>

            <div class="resume-preview">
              <div class="preview-name">{{ previewContent(r).name || '求职者' }}</div>
              <div class="preview-summary">{{ previewContent(r).summary || '' }}</div>
              <div class="preview-section">
                <span v-for="h in previewContent(r).highlights || []" :key="h" class="bdyh-tag-strip">{{ h }}</span>
              </div>
            </div>
          </div>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<style scoped>
.gen-bar {
  display: flex;
  gap: 12px;
  align-items: center;
  flex-wrap: wrap;
}
.resume-card {
  border: 1px solid var(--bdyh-border);
  border-radius: 8px;
  padding: 14px 16px;
  margin-bottom: 12px;
}
.resume-title {
  font-size: 15px;
  font-weight: 600;
}
.resume-preview {
  margin-top: 10px;
  background: #f9fafc;
  padding: 10px 12px;
  border-radius: 6px;
  border: 1px solid var(--bdyh-border);
}
.preview-name {
  font-size: 16px;
  font-weight: 700;
  color: var(--bdyh-primary-dark);
}
.preview-summary {
  margin: 6px 0;
  color: #374151;
  font-size: 13px;
  line-height: 1.6;
}
.dl-link {
  text-decoration: none;
}
</style>
