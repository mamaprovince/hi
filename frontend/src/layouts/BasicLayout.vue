<script setup>
// 基础布局：左侧菜单 + 顶部状态栏 + 右侧内容
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useSystemStore } from '@/stores/system'

const route = useRoute()
const router = useRouter()
const systemStore = useSystemStore()

// 从路由表读取菜单
const menus = computed(() => {
  const root = router.options.routes.find((r) => r.path === '/')
  return (root?.children || [])
    .filter((c) => !c.meta?.hidden)
    .map((c) => ({
      path: '/' + c.path,
      title: c.meta?.title || c.name,
      icon: c.meta?.icon || 'Menu',
    }))
})

const activePath = computed(() => '/' + (route.path.split('/')[1] || 'dashboard'))

const llmReady = computed(() => systemStore.info?.llm?.configured)
const llmText = computed(() => {
  const llm = systemStore.info?.llm || {}
  if (!llm.provider) return '后端未连接'
  return `${llm.provider} · ${llm.model || '-'}`
})

onMounted(() => {
  systemStore.refresh()
})
</script>

<template>
  <el-container class="layout-root">
    <el-aside width="220px" class="layout-aside">
      <div class="brand">
        <div class="brand-logo">BD</div>
        <div class="brand-text">
          <div class="brand-title">智能求职分析系统</div>
        </div>
      </div>

      <el-menu
        :default-active="activePath"
        router
        class="layout-menu"
        text-color="#cfd6e4"
        active-text-color="#ffffff"
        background-color="transparent"
      >
        <el-menu-item v-for="m in menus" :key="m.path" :index="m.path">
          <el-icon><component :is="m.icon" /></el-icon>
          <span>{{ m.title }}</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="layout-header">
        <div class="header-title">
          {{ route.meta?.title || '总览' }}
        </div>
        <div class="header-right">
          <el-tag
            :type="llmReady ? 'success' : 'warning'"
            effect="plain"
            size="small"
            class="llm-tag"
          >
            {{ llmReady ? '大模型已配置' : '大模型未配置' }}
          </el-tag>
          <span class="llm-info">{{ llmText }}</span>
        </div>
      </el-header>

      <el-main class="layout-main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<style scoped>
.layout-root {
  height: 100vh;
}

.layout-aside {
  background: linear-gradient(180deg, #102a4c 0%, #0b1f3a 100%);
  color: #fff;
  border-right: 1px solid rgba(255, 255, 255, 0.04);
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 18px 18px 14px 18px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.brand-logo {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  background: linear-gradient(135deg, #1f6feb, #6ea8ff);
  color: #fff;
  font-weight: 700;
  text-align: center;
  line-height: 36px;
  letter-spacing: 1px;
}

.brand-title {
  font-size: 15px;
  font-weight: 600;
  color: #fff;
}

.brand-sub {
  font-size: 12px;
  color: #9bb3d3;
}

.layout-menu {
  border-right: none;
  margin-top: 8px;
}

.layout-menu :deep(.el-menu-item) {
  height: 44px;
  line-height: 44px;
  margin: 4px 10px;
  border-radius: 6px;
}

.layout-menu :deep(.el-menu-item.is-active) {
  background: rgba(31, 111, 235, 0.25);
}

.layout-menu :deep(.el-menu-item:hover) {
  background: rgba(255, 255, 255, 0.06);
}

.layout-header {
  background: #fff;
  border-bottom: 1px solid var(--bdyh-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 56px;
}

.header-title {
  font-size: 16px;
  font-weight: 600;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.llm-info {
  color: var(--bdyh-text-secondary);
  font-size: 13px;
}

.layout-main {
  background: var(--bdyh-bg);
  padding: 0;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.18s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
