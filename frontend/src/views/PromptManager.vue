<script setup>
// Prompt 管理 + 大模型调用日志
import { onMounted, ref, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  fetchPrompts, fetchDefaults, updatePrompt, createPrompt,
  activatePrompt, fetchLogs,
} from '@/api/prompt'

const prompts = ref([])
const defaults = ref({})
const logs = ref([])
const activeName = ref('prompts')
const editing = ref(null) // 当前编辑中的 prompt
const drawerVisible = ref(false)
const createDialog = ref(false)
const createForm = ref({ code: 'profile_extract', version: '', name: '', system_prompt: '', user_prompt: '' })

async function loadAll() {
  prompts.value = await fetchPrompts()
  defaults.value = await fetchDefaults()
}
async function loadLogs() {
  logs.value = await fetchLogs()
}

const grouped = computed(() => {
  const m = {}
  for (const p of prompts.value) {
    if (!m[p.code]) m[p.code] = []
    m[p.code].push(p)
  }
  return m
})

const sceneNames = {
  profile_extract: '画像抽取',
  job_extract: '岗位抽取',
  match_rerank: '匹配重排',
  resume_generate: '简历生成',
}

function startEdit(p) {
  editing.value = JSON.parse(JSON.stringify(p))
  drawerVisible.value = true
}

async function save() {
  if (!editing.value) return
  await updatePrompt(editing.value.id, editing.value)
  ElMessage.success('已保存')
  drawerVisible.value = false
  editing.value = null
  loadAll()
}

async function activate(p) {
  await activatePrompt(p.id)
  ElMessage.success(`已激活 ${p.name}`)
  loadAll()
}

async function onCreate() {
  if (!createForm.value.code || !createForm.value.version) {
    ElMessage.warning('编码与版本必填')
    return
  }
  await createPrompt({ ...createForm.value, is_active: 1 })
  ElMessage.success('新增成功')
  createDialog.value = false
  createForm.value = { code: 'profile_extract', version: '', name: '', system_prompt: '', user_prompt: '' }
  loadAll()
}

function fillFromDefault() {
  const d = defaults.value?.[createForm.value.code]
  if (d) {
    createForm.value.system_prompt = d.system
    createForm.value.user_prompt = d.user
  }
}

onMounted(async () => {
  await loadAll()
  await loadLogs()
})
</script>

<template>
  <div class="bdyh-page">
    <div class="bdyh-card">
      <h3 class="bdyh-page-title">Prompt 与大模型日志</h3>
      <p class="bdyh-page-desc">管理四类业务 Prompt 模板，可新增版本以做控制变量实验；同时查看大模型调用日志。</p>
    </div>

    <el-tabs v-model="activeName" class="bdyh-card" style="padding-top: 4px">
      <el-tab-pane label="Prompt 模板" name="prompts">
        <div class="bdyh-flex-between" style="margin-bottom: 8px">
          <span class="bdyh-meta">同一 code 可有多个版本，激活其中一条用于在线业务。</span>
          <el-button type="primary" @click="createDialog = true">新增 Prompt 版本</el-button>
        </div>

        <div v-for="(items, code) in grouped" :key="code" class="prompt-group">
          <div class="prompt-group-title">
            {{ sceneNames[code] || code }} <span class="bdyh-meta">({{ code }})</span>
          </div>
          <el-table :data="items" stripe size="small">
            <el-table-column prop="version" label="版本" width="80" />
            <el-table-column prop="name" label="名称" />
            <el-table-column prop="description" label="描述" />
            <el-table-column label="启用" width="80">
              <template #default="{ row }">
                <el-tag v-if="row.is_active" type="success" size="small">启用</el-tag>
                <el-tag v-else type="info" size="small">禁用</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200">
              <template #default="{ row }">
                <el-button link size="small" @click="startEdit(row)">查看 / 编辑</el-button>
                <el-button v-if="!row.is_active" link type="primary" size="small" @click="activate(row)">激活</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>

      <el-tab-pane label="调用日志" name="logs">
        <div class="bdyh-flex-between" style="margin-bottom: 8px">
          <span class="bdyh-meta">最近 100 条调用记录</span>
          <el-button @click="loadLogs">刷新</el-button>
        </div>
        <el-table :data="logs" size="small" stripe>
          <el-table-column prop="id" label="ID" width="60" />
          <el-table-column prop="scene" label="场景" width="140" />
          <el-table-column prop="provider" label="提供方" width="100" />
          <el-table-column prop="model" label="模型" width="160" />
          <el-table-column prop="tokens_input" label="入 token" width="100" />
          <el-table-column prop="tokens_output" label="出 token" width="100" />
          <el-table-column prop="latency_ms" label="耗时(ms)" width="100" />
          <el-table-column prop="status" label="状态" width="80">
            <template #default="{ row }">
              <el-tag :type="row.status === 'success' ? 'success' : 'danger'" size="small">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="时间" />
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <!-- 编辑抽屉 -->
    <el-drawer v-model="drawerVisible" title="编辑 Prompt" size="60%" :show-close="true" @close="editing = null">
      <div v-if="editing">
        <el-form label-width="100px">
          <el-form-item label="编码">{{ editing.code }} @ {{ editing.version }}</el-form-item>
          <el-form-item label="名称">
            <el-input v-model="editing.name" />
          </el-form-item>
          <el-form-item label="描述">
            <el-input v-model="editing.description" />
          </el-form-item>
          <el-form-item label="System Prompt">
            <el-input v-model="editing.system_prompt" type="textarea" :rows="6" />
          </el-form-item>
          <el-form-item label="User Prompt">
            <el-input v-model="editing.user_prompt" type="textarea" :rows="14" />
            <div class="bdyh-meta" style="margin-top: 4px">
              支持占位符：{{ '{raw_text}' }} / {{ '{title}' }} / {{ '{description}' }} / {{ '{profile_json}' }} / {{ '{jobs_json}' }} / {{ '{job_json}' }}
            </div>
          </el-form-item>
          <el-form-item label="启用">
            <el-switch v-model="editing.is_active" :active-value="1" :inactive-value="0" />
          </el-form-item>
        </el-form>
        <div style="text-align: right">
          <el-button @click="drawerVisible = false">取消</el-button>
          <el-button type="primary" @click="save">保存</el-button>
        </div>
      </div>
    </el-drawer>

    <!-- 新增 -->
    <el-dialog v-model="createDialog" title="新增 Prompt 版本" width="720px">
      <el-form label-width="100px">
        <el-form-item label="编码">
          <el-select v-model="createForm.code" style="width: 100%">
            <el-option label="画像抽取 profile_extract" value="profile_extract" />
            <el-option label="岗位抽取 job_extract" value="job_extract" />
            <el-option label="匹配重排 match_rerank" value="match_rerank" />
            <el-option label="简历生成 resume_generate" value="resume_generate" />
          </el-select>
        </el-form-item>
        <el-form-item label="版本">
          <el-input v-model="createForm.version" placeholder="如 v2" />
        </el-form-item>
        <el-form-item label="名称">
          <el-input v-model="createForm.name" placeholder="自定义版本名" />
        </el-form-item>
        <el-form-item>
          <el-button size="small" @click="fillFromDefault">使用默认模板填充</el-button>
        </el-form-item>
        <el-form-item label="System">
          <el-input v-model="createForm.system_prompt" type="textarea" :rows="4" />
        </el-form-item>
        <el-form-item label="User">
          <el-input v-model="createForm.user_prompt" type="textarea" :rows="10" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialog = false">取消</el-button>
        <el-button type="primary" @click="onCreate">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.prompt-group {
  margin-bottom: 16px;
}
.prompt-group-title {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 6px;
  padding-left: 8px;
  border-left: 3px solid var(--bdyh-primary);
}
</style>
