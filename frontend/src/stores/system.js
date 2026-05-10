// 系统信息 store（侧边栏/头部展示用）
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getSystemInfo, getSystemStats } from '@/api/system'

export const useSystemStore = defineStore('system', () => {
  const info = ref({})
  const stats = ref({})
  const loaded = ref(false)

  async function refresh() {
    try {
      const [i, s] = await Promise.all([getSystemInfo(), getSystemStats()])
      info.value = i || {}
      stats.value = s || {}
      loaded.value = true
    } catch (e) {
      // 静默失败：未启动后端时不阻塞页面
    }
  }

  return { info, stats, loaded, refresh }
})
