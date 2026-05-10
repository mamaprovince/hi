<script setup>
// 岗位库列表 + 采集入口
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { fetchJobs, triggerCrawl } from '@/api/job'

const router = useRouter()

const query = reactive({ keyword: '', city: '', industry: '', page: 1, page_size: 12 })
const total = ref(0)
const items = ref([])
const loading = ref(false)
const crawling = ref(false)

const urlsDialog = ref(false)
const urlsText = ref('')

async function load() {
  loading.value = true
  try {
    const data = await fetchJobs(query)
    items.value = data?.items || []
    total.value = data?.total || 0
  } finally {
    loading.value = false
  }
}

function onSearch() {
  query.page = 1
  load()
}

function reset() {
  query.keyword = ''
  query.city = ''
  query.industry = ''
  query.page = 1
  load()
}

async function loadSample() {
  crawling.value = true
  try {
    const r = await triggerCrawl({ type: 'sample' })
    ElMessage.success(`已加载示例岗位：新增 ${r.inserted} 条，更新 ${r.updated} 条`)
    load()
  } finally {
    crawling.value = false
  }
}

async function crawlUrls() {
  const urls = urlsText.value.split(/\s+/).filter(Boolean)
  if (!urls.length) {
    ElMessage.warning('请输入至少一个 URL')
    return
  }
  crawling.value = true
  try {
    const r = await triggerCrawl({ type: 'urls', urls })
    ElMessage.success(`抓取完成：成功 ${r.inserted} 条，失败 ${r.failed?.length || 0} 条`)
    urlsDialog.value = false
    urlsText.value = ''
    load()
  } finally {
    crawling.value = false
  }
}

function tagsOf(j) {
  return (j.skills || j.keywords || '').split(',').map((s) => s.trim()).filter(Boolean).slice(0, 6)
}

onMounted(load)
</script>

<template>
  <div class="bdyh-page">
    <div class="bdyh-card">
      <h3 class="bdyh-page-title">岗位库</h3>
      <p class="bdyh-page-desc">管理系统中的岗位数据，可加载示例岗位或抓取公开 URL。</p>

      <div class="search-bar">
        <el-input v-model="query.keyword" placeholder="关键字 / 公司 / 技能" clearable style="width: 240px" @keyup.enter="onSearch" />
        <el-input v-model="query.city" placeholder="城市" clearable style="width: 140px" @keyup.enter="onSearch" />
        <el-input v-model="query.industry" placeholder="行业" clearable style="width: 160px" @keyup.enter="onSearch" />
        <el-button type="primary" @click="onSearch">查询</el-button>
        <el-button @click="reset">重置</el-button>
        <div class="search-actions">
          <el-button :loading="crawling" @click="loadSample">加载示例岗位</el-button>
          <el-button @click="urlsDialog = true">URL 抓取</el-button>
        </div>
      </div>
    </div>

    <div class="bdyh-card" v-loading="loading">
      <div v-if="!items.length" class="bdyh-empty">暂无岗位，请先点击"加载示例岗位"或"URL 抓取"。</div>
      <el-row :gutter="16">
        <el-col v-for="job in items" :key="job.id" :span="8">
          <div class="job-card" @click="router.push(`/jobs/${job.id}`)">
            <div class="bdyh-flex-between">
              <div class="job-title">{{ job.title }}</div>
              <span class="job-salary">{{ job.salary || '面议' }}</span>
            </div>
            <div class="job-meta">
              <span>{{ job.company || '-' }}</span>
              <el-divider direction="vertical" />
              <span>{{ job.city || '-' }}</span>
              <el-divider direction="vertical" />
              <span>{{ job.experience || '经验不限' }}</span>
              <el-divider direction="vertical" />
              <span>{{ job.degree || '学历不限' }}</span>
            </div>
            <div class="job-tags">
              <span v-for="t in tagsOf(job)" :key="t" class="bdyh-tag-strip">{{ t }}</span>
            </div>
            <div class="job-foot">
              <span class="bdyh-meta">{{ job.industry || '-' }} · {{ job.source || '-' }}</span>
            </div>
          </div>
        </el-col>
      </el-row>

      <el-pagination
        v-if="total > query.page_size"
        background
        layout="total, prev, pager, next"
        :total="total"
        v-model:current-page="query.page"
        :page-size="query.page_size"
        @current-change="load"
        style="margin-top: 12px; justify-content: flex-end; display: flex"
      />
    </div>

    <el-dialog v-model="urlsDialog" title="URL 抓取" width="560px">
      <p class="bdyh-meta">每行一个公开岗位详情页 URL；系统会请求页面并解析标题与正文。</p>
      <el-input v-model="urlsText" type="textarea" :rows="6" placeholder="https://example.com/job/123" />
      <template #footer>
        <el-button @click="urlsDialog = false">取消</el-button>
        <el-button type="primary" :loading="crawling" @click="crawlUrls">开始抓取</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.search-bar {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}
.search-actions {
  margin-left: auto;
  display: flex;
  gap: 8px;
}
.job-card {
  border: 1px solid var(--bdyh-border);
  border-radius: 8px;
  padding: 14px 16px;
  margin-bottom: 14px;
  cursor: pointer;
  transition: all 0.15s;
  background: #fff;
}
.job-card:hover {
  border-color: var(--bdyh-primary);
  box-shadow: 0 4px 14px rgba(31, 111, 235, 0.08);
}
.job-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--bdyh-text);
}
.job-salary {
  color: var(--bdyh-warning);
  font-weight: 600;
}
.job-meta {
  margin-top: 6px;
  color: var(--bdyh-text-secondary);
  font-size: 13px;
}
.job-tags {
  margin-top: 8px;
  min-height: 22px;
}
.job-foot {
  margin-top: 6px;
  display: flex;
  justify-content: space-between;
}
</style>
