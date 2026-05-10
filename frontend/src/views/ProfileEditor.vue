<script setup>
// 求职画像页：自然语言输入 → 大模型解析 → 可编辑结构化画像
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { fetchProfile, parseProfile, updateProfile } from '@/api/profile'

const loading = ref(false)
const parsing = ref(false)
const saving = ref(false)
const rawText = ref('')

const initialModel = () => ({
  summary: '',
  target_position: '',
  target_industry: '',
  target_city: '',
  expected_salary: '',
  job_type: '',
  educations: [],
  work_experiences: [],
  project_experiences: [],
  skills: [],
})

const model = reactive(initialModel())

// 从后端拉取已有画像
async function load() {
  loading.value = true
  try {
    const data = await fetchProfile()
    if (data && Object.keys(data).length) {
      Object.assign(model, initialModel(), data)
      rawText.value = data.raw_text || ''
    }
  } finally {
    loading.value = false
  }
}

// 调用大模型解析
async function onParse() {
  if (!rawText.value.trim()) {
    ElMessage.warning('请先填写自述内容')
    return
  }
  parsing.value = true
  try {
    const data = await parseProfile(rawText.value)
    const profile = data.profile || data.parsed || {}
    Object.assign(model, initialModel(), profile)
    ElMessage.success('画像解析完成')
  } finally {
    parsing.value = false
  }
}

// 保存
async function onSave() {
  saving.value = true
  try {
    const payload = JSON.parse(JSON.stringify(model))
    payload.raw_text = rawText.value
    await updateProfile(payload)
    ElMessage.success('保存成功')
    await load()
  } finally {
    saving.value = false
  }
}

function addItem(arr, item) { arr.push(item) }
function removeItem(arr, idx) { arr.splice(idx, 1) }

const sampleText = `本人 2025 届本科毕业生，计算机科学与技术专业，希望在北京从事 Python 后端 / 数据分析方向的工作，期望薪资 12-15K。
在校期间使用 Flask 完成了一个个人博客系统，掌握 MySQL、Redis 基础。
实习经历：在某互联网公司担任数据分析实习生 3 个月，使用 SQL、pandas 完成业务报表。
技能：Python（熟练）、SQL（熟练）、Flask（掌握）、MySQL（掌握）、Linux（了解）。`

function fillSample() {
  rawText.value = sampleText
}

onMounted(load)
</script>

<template>
  <div class="bdyh-page" v-loading="loading">
    <div class="bdyh-card">
      <h3 class="bdyh-page-title">求职画像</h3>
      <p class="bdyh-page-desc">
        在下方填写或粘贴自我介绍 / 求职背景，点击"智能解析"由大模型自动结构化抽取。
      </p>
      <div class="bdyh-flex" style="margin-bottom: 8px">
        <el-button type="primary" :loading="parsing" @click="onParse">智能解析</el-button>
        <el-button @click="fillSample">填入示例</el-button>
        <span class="bdyh-meta">提示：请尽量包含教育、实习、项目、技能、求职意向等信息</span>
      </div>
      <el-input
        v-model="rawText"
        type="textarea"
        :rows="8"
        placeholder="例如：本人 2025 届毕业生，计算机专业，希望在北京从事后端开发……"
      />
    </div>

    <div class="bdyh-card">
      <div class="bdyh-section-title">求职意向</div>
      <el-row :gutter="16">
        <el-col :span="6">
          <el-input v-model="model.target_position" placeholder="目标岗位" />
        </el-col>
        <el-col :span="6">
          <el-input v-model="model.target_industry" placeholder="目标行业" />
        </el-col>
        <el-col :span="6">
          <el-input v-model="model.target_city" placeholder="目标城市" />
        </el-col>
        <el-col :span="6">
          <el-input v-model="model.expected_salary" placeholder="期望薪资 例如 15K" />
        </el-col>
      </el-row>
      <el-row :gutter="16" style="margin-top: 12px">
        <el-col :span="6">
          <el-select v-model="model.job_type" placeholder="工作类型" style="width: 100%" clearable>
            <el-option label="全职" value="全职" />
            <el-option label="实习" value="实习" />
            <el-option label="兼职" value="兼职" />
          </el-select>
        </el-col>
        <el-col :span="18">
          <el-input v-model="model.summary" placeholder="自我评价 / 求职定位" />
        </el-col>
      </el-row>
    </div>

    <div class="bdyh-card">
      <div class="bdyh-flex-between">
        <div class="bdyh-section-title" style="margin: 0">教育经历</div>
        <el-button size="small" @click="addItem(model.educations, { school:'',degree:'',major:'',start_date:'',end_date:'',description:'' })">新增</el-button>
      </div>
      <div v-if="!model.educations.length" class="bdyh-empty">暂无教育经历，可点击右侧"新增"。</div>
      <div v-for="(it, idx) in model.educations" :key="idx" class="exp-block">
        <el-row :gutter="12">
          <el-col :span="6"><el-input v-model="it.school" placeholder="学校" /></el-col>
          <el-col :span="4"><el-input v-model="it.degree" placeholder="学历" /></el-col>
          <el-col :span="6"><el-input v-model="it.major" placeholder="专业" /></el-col>
          <el-col :span="4"><el-input v-model="it.start_date" placeholder="开始 例 2021.09" /></el-col>
          <el-col :span="4"><el-input v-model="it.end_date" placeholder="结束 例 2025.06" /></el-col>
        </el-row>
        <el-input v-model="it.description" type="textarea" :rows="2" style="margin-top: 8px" placeholder="在校经历描述" />
        <el-button link type="danger" size="small" @click="removeItem(model.educations, idx)">删除</el-button>
      </div>
    </div>

    <div class="bdyh-card">
      <div class="bdyh-flex-between">
        <div class="bdyh-section-title" style="margin: 0">实习 / 工作经历</div>
        <el-button size="small" @click="addItem(model.work_experiences, { company:'',position:'',start_date:'',end_date:'',description:'',achievements:'' })">新增</el-button>
      </div>
      <div v-if="!model.work_experiences.length" class="bdyh-empty">暂无工作经历。</div>
      <div v-for="(it, idx) in model.work_experiences" :key="idx" class="exp-block">
        <el-row :gutter="12">
          <el-col :span="6"><el-input v-model="it.company" placeholder="公司" /></el-col>
          <el-col :span="6"><el-input v-model="it.position" placeholder="岗位" /></el-col>
          <el-col :span="6"><el-input v-model="it.start_date" placeholder="开始" /></el-col>
          <el-col :span="6"><el-input v-model="it.end_date" placeholder="结束" /></el-col>
        </el-row>
        <el-input v-model="it.description" type="textarea" :rows="2" style="margin-top: 8px" placeholder="工作内容" />
        <el-input v-model="it.achievements" type="textarea" :rows="2" style="margin-top: 8px" placeholder="工作成果（建议量化）" />
        <el-button link type="danger" size="small" @click="removeItem(model.work_experiences, idx)">删除</el-button>
      </div>
    </div>

    <div class="bdyh-card">
      <div class="bdyh-flex-between">
        <div class="bdyh-section-title" style="margin: 0">项目经历</div>
        <el-button size="small" @click="addItem(model.project_experiences, { name:'',role:'',start_date:'',end_date:'',tech_stack:'',description:'',achievements:'' })">新增</el-button>
      </div>
      <div v-if="!model.project_experiences.length" class="bdyh-empty">暂无项目经历。</div>
      <div v-for="(it, idx) in model.project_experiences" :key="idx" class="exp-block">
        <el-row :gutter="12">
          <el-col :span="6"><el-input v-model="it.name" placeholder="项目名称" /></el-col>
          <el-col :span="4"><el-input v-model="it.role" placeholder="角色" /></el-col>
          <el-col :span="4"><el-input v-model="it.start_date" placeholder="开始" /></el-col>
          <el-col :span="4"><el-input v-model="it.end_date" placeholder="结束" /></el-col>
          <el-col :span="6"><el-input v-model="it.tech_stack" placeholder="技术栈" /></el-col>
        </el-row>
        <el-input v-model="it.description" type="textarea" :rows="2" style="margin-top: 8px" placeholder="项目描述" />
        <el-input v-model="it.achievements" type="textarea" :rows="2" style="margin-top: 8px" placeholder="项目成果（建议量化）" />
        <el-button link type="danger" size="small" @click="removeItem(model.project_experiences, idx)">删除</el-button>
      </div>
    </div>

    <div class="bdyh-card">
      <div class="bdyh-flex-between">
        <div class="bdyh-section-title" style="margin: 0">技能</div>
        <el-button size="small" @click="addItem(model.skills, { name:'',level:'掌握',category:'编程' })">新增</el-button>
      </div>
      <div v-if="!model.skills.length" class="bdyh-empty">暂无技能。</div>
      <el-row v-for="(it, idx) in model.skills" :key="idx" :gutter="12" class="skill-row">
        <el-col :span="8"><el-input v-model="it.name" placeholder="技能名" /></el-col>
        <el-col :span="6">
          <el-select v-model="it.level" placeholder="熟练度" style="width: 100%">
            <el-option label="精通" value="精通" />
            <el-option label="熟练" value="熟练" />
            <el-option label="掌握" value="掌握" />
            <el-option label="了解" value="了解" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="it.category" placeholder="类别" style="width: 100%">
            <el-option label="编程" value="编程" />
            <el-option label="工具" value="工具" />
            <el-option label="语言" value="语言" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-button link type="danger" @click="removeItem(model.skills, idx)">删除</el-button>
        </el-col>
      </el-row>
    </div>

    <div class="bdyh-card save-bar">
      <el-button type="primary" :loading="saving" @click="onSave">保存画像</el-button>
      <el-button @click="load">还原</el-button>
    </div>
  </div>
</template>

<style scoped>
.exp-block {
  border: 1px dashed var(--bdyh-border);
  border-radius: 6px;
  padding: 12px;
  margin-bottom: 10px;
}
.skill-row {
  margin-bottom: 8px;
}
.save-bar {
  position: sticky;
  bottom: 0;
  z-index: 10;
}
</style>
