<script setup>
// 实验评估
import { onMounted, ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import {
  fetchCases, seedCases, createCase,
  fetchRuns, fetchResults, runEvaluation,
} from '@/api/evaluation'
import { fetchPrompts } from '@/api/prompt'

const activeName = ref('runs')
const cases = ref([])
const runs = ref([])
const results = ref([])
const prompts = ref([])

const sceneFilter = ref('')
const sceneOpts = [
  { label: '全部', value: '' },
  { label: '画像抽取 profile_extract', value: 'profile_extract' },
  { label: '岗位抽取 job_extract', value: 'job_extract' },
]

const runForm = ref({
  scene: 'profile_extract',
  name: '',
  prompt_code: '',
  prompt_version: '',
})
const running = ref(false)
const seeding = ref(false)

const caseDialog = ref(false)
const caseForm = ref({ scene: 'profile_extract', name: '', input_json: '', expected_json: '', tags: '' })

async function loadAll() {
  cases.value = await fetchCases(sceneFilter.value || undefined)
  runs.value = await fetchRuns(sceneFilter.value || undefined)
  prompts.value = await fetchPrompts()
}

async function showResults(run) {
  results.value = await fetchResults(run.id)
  ElMessage.success(`已加载 ${results.value.length} 条结果`)
}

async function onSeed() {
  seeding.value = true
  try {
    const r = await seedCases()
    ElMessage.success(`已植入 ${r.inserted} 条样本`)
    loadAll()
  } finally {
    seeding.value = false
  }
}

async function onRun() {
  if (!runForm.value.scene) {
    ElMessage.warning('请选择场景')
    return
  }
  running.value = true
  try {
    const r = await runEvaluation({
      ...runForm.value,
      name: runForm.value.name || `${runForm.value.scene}-实验-${Date.now()}`,
    })
    ElMessage.success(`实验完成：准确率 ${r.accuracy}% (${r.passed_cases}/${r.total_cases})`)
    loadAll()
  } finally {
    running.value = false
  }
}

async function onCreateCase() {
  try {
    let inp = caseForm.value.input_json
    let exp = caseForm.value.expected_json
    if (typeof inp === 'string') inp = JSON.parse(inp || '{}')
    if (typeof exp === 'string') exp = JSON.parse(exp || '{}')
    await createCase({ ...caseForm.value, input_json: inp, expected_json: exp })
    ElMessage.success('样本已添加')
    caseDialog.value = false
    caseForm.value = { scene: 'profile_extract', name: '', input_json: '', expected_json: '', tags: '' }
    loadAll()
  } catch (e) {
    ElMessage.error('JSON 解析失败：' + e.message)
  }
}

const promptsForScene = computed(() =>
  prompts.value.filter((p) => p.code === runForm.value.scene),
)

onMounted(loadAll)
</script>

<template>
  <div class="bdyh-page">
    <div class="bdyh-card">
      <h3 class="bdyh-page-title">实验评估</h3>
      <p class="bdyh-page-desc">支撑论文中的控制变量实验：测试集准确率、平均耗时、不同 Prompt 版本对比。</p>
      <div class="bdyh-flex" style="gap: 16px; flex-wrap: wrap">
        <el-select v-model="sceneFilter" placeholder="场景过滤" style="width: 240px" @change="loadAll">
          <el-option v-for="o in sceneOpts" :key="o.value" :label="o.label" :value="o.value" />
        </el-select>
        <el-button :loading="seeding" @click="onSeed">植入示例样本</el-button>
        <el-button @click="caseDialog = true">新增测试样本</el-button>
      </div>
    </div>

    <div class="bdyh-card">
      <div class="bdyh-section-title">运行新实验</div>
      <div class="bdyh-flex" style="gap: 12px; flex-wrap: wrap">
        <el-select v-model="runForm.scene" placeholder="场景" style="width: 220px">
          <el-option label="画像抽取 profile_extract" value="profile_extract" />
          <el-option label="岗位抽取 job_extract" value="job_extract" />
        </el-select>
        <el-input v-model="runForm.name" placeholder="实验名（可选）" style="width: 220px" />
        <el-select v-model="runForm.prompt_code" placeholder="Prompt 编码（可选）" clearable style="width: 200px">
          <el-option v-for="p in [...new Set(prompts.map(x=>x.code))]" :key="p" :label="p" :value="p" />
        </el-select>
        <el-select v-model="runForm.prompt_version" placeholder="Prompt 版本（可选）" clearable style="width: 160px">
          <el-option v-for="p in promptsForScene" :key="p.id" :label="`${p.version} (${p.name})`" :value="p.version" />
        </el-select>
        <el-button type="primary" :loading="running" @click="onRun">运行实验</el-button>
      </div>
    </div>

    <el-tabs v-model="activeName" class="bdyh-card" style="padding-top: 4px">
      <el-tab-pane label="实验记录" name="runs">
        <el-table :data="runs" stripe size="small">
          <el-table-column prop="id" label="ID" width="60" />
          <el-table-column prop="scene" label="场景" width="160" />
          <el-table-column prop="name" label="实验名" />
          <el-table-column prop="prompt_code" label="Prompt 编码" width="160" />
          <el-table-column prop="prompt_version" label="版本" width="80" />
          <el-table-column prop="model" label="模型" width="160" />
          <el-table-column prop="total_cases" label="样本数" width="80" />
          <el-table-column prop="passed_cases" label="通过数" width="80" />
          <el-table-column prop="accuracy" label="准确率(%)" width="100" />
          <el-table-column prop="avg_latency" label="平均耗时(ms)" width="120" />
          <el-table-column prop="created_at" label="时间" width="180" />
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button link size="small" @click="showResults(row)">查看明细</el-button>
            </template>
          </el-table-column>
        </el-table>

        <div v-if="results.length" class="bdyh-card" style="margin-top: 12px">
          <div class="bdyh-section-title">实验明细</div>
          <el-table :data="results" stripe size="small">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="case_id" label="样本ID" width="80" />
            <el-table-column prop="passed" label="通过" width="70">
              <template #default="{ row }">
                <el-tag :type="row.passed ? 'success' : 'danger'" size="small">{{ row.passed ? '是' : '否' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="score" label="得分" width="80" />
            <el-table-column prop="latency_ms" label="耗时(ms)" width="100" />
            <el-table-column prop="diff" label="差异（前几条）" />
          </el-table>
        </div>
      </el-tab-pane>

      <el-tab-pane label="测试样本" name="cases">
        <el-table :data="cases" stripe size="small">
          <el-table-column prop="id" label="ID" width="60" />
          <el-table-column prop="scene" label="场景" width="160" />
          <el-table-column prop="name" label="名称" />
          <el-table-column prop="tags" label="标签" />
          <el-table-column label="输入预览">
            <template #default="{ row }">
              <span class="bdyh-meta">{{ (row.input_json || '').slice(0, 80) }}…</span>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="caseDialog" title="新增测试样本" width="640px">
      <el-form label-width="100px">
        <el-form-item label="场景">
          <el-select v-model="caseForm.scene" style="width: 100%">
            <el-option label="profile_extract" value="profile_extract" />
            <el-option label="job_extract" value="job_extract" />
          </el-select>
        </el-form-item>
        <el-form-item label="名称">
          <el-input v-model="caseForm.name" />
        </el-form-item>
        <el-form-item label="输入 JSON">
          <el-input v-model="caseForm.input_json" type="textarea" :rows="6" placeholder='{"raw_text":"..."}' />
        </el-form-item>
        <el-form-item label="期望 JSON">
          <el-input v-model="caseForm.expected_json" type="textarea" :rows="6" placeholder='{"target_position":"..."}' />
        </el-form-item>
        <el-form-item label="标签">
          <el-input v-model="caseForm.tags" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="caseDialog = false">取消</el-button>
        <el-button type="primary" @click="onCreateCase">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>
