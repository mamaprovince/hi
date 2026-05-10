// 应用入口
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'

import 'element-plus/dist/index.css'
import * as ElIcons from '@element-plus/icons-vue'
import './styles/global.css'

const app = createApp(App)
app.use(createPinia())
app.use(router)

// 全局注册 Element Plus 所有图标，便于 <component :is="iconName" /> 直接使用
for (const [name, comp] of Object.entries(ElIcons)) {
  app.component(name, comp)
}

app.mount('#app')
