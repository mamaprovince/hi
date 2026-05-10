// 路由配置
import { createRouter, createWebHashHistory } from 'vue-router'

// 路由懒加载
const routes = [
  {
    path: '/',
    component: () => import('@/layouts/BasicLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        meta: { title: '总览', icon: 'DataAnalysis' },
        component: () => import('@/views/Dashboard.vue'),
      },
      {
        path: 'profile',
        name: 'Profile',
        meta: { title: '求职画像', icon: 'User' },
        component: () => import('@/views/ProfileEditor.vue'),
      },
      {
        path: 'jobs',
        name: 'Jobs',
        meta: { title: '岗位库', icon: 'Suitcase' },
        component: () => import('@/views/JobList.vue'),
      },
      {
        path: 'jobs/:id',
        name: 'JobDetail',
        meta: { title: '岗位详情', hidden: true },
        component: () => import('@/views/JobDetail.vue'),
      },
      {
        path: 'match',
        name: 'Match',
        meta: { title: '智能匹配', icon: 'Aim' },
        component: () => import('@/views/MatchResult.vue'),
      },
      {
        path: 'resume',
        name: 'Resume',
        meta: { title: '简历定制', icon: 'Document' },
        component: () => import('@/views/ResumeStudio.vue'),
      },
      {
        path: 'prompt',
        name: 'Prompt',
        meta: { title: 'Prompt 管理', icon: 'EditPen' },
        component: () => import('@/views/PromptManager.vue'),
      },
      {
        path: 'evaluation',
        name: 'Evaluation',
        meta: { title: '实验评估', icon: 'TrendCharts' },
        component: () => import('@/views/Evaluation.vue'),
      },
    ],
  },
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
})

router.afterEach((to) => {
  if (to.meta?.title) {
    document.title = `${to.meta.title} · 求职分析`
  }
})

export default router
