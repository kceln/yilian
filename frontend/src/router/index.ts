import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'

/**
 * 路由表。
 * 首页（Dashboard）与学习中心已可用，其余业务模块待后续阶段开发。
 */
const routes: RouteRecordRaw[] = [
  {
    path: '/',
    component: () => import('@/layouts/DefaultLayout.vue'),
    children: [
      {
        path: '',
        name: 'dashboard',
        component: () => import('@/views/DashboardView.vue'),
        meta: { title: '学习概览', breadcrumb: '首页' },
      },
      {
        path: 'learning',
        name: 'learning',
        component: () => import('@/views/learning/LearningView.vue'),
        meta: { title: '学习中心', breadcrumb: '首页' },
      },
      {
        path: 'learning/:slug',
        name: 'learning-article',
        component: () => import('@/views/learning/ArticleDetailView.vue'),
        meta: { title: '文章阅读', breadcrumb: '学习中心' },
      },
      {
        path: 'practice',
        name: 'practice',
        component: () => import('@/views/practice/PracticeHomeView.vue'),
        meta: { title: '题库练习', breadcrumb: '首页' },
      },
      {
        path: 'practice/questions',
        name: 'practice-questions',
        component: () => import('@/views/practice/PracticeListView.vue'),
        meta: { title: '题目列表', breadcrumb: '题库练习' },
      },
      {
        path: 'practice/questions/:slug',
        name: 'practice-question',
        component: () => import('@/views/practice/PracticeQuestionView.vue'),
        meta: { title: '题目练习', breadcrumb: '题目列表' },
      },
      {
        path: 'practice/attempts',
        name: 'practice-attempts',
        component: () => import('@/views/practice/AttemptListView.vue'),
        meta: { title: '我的练习记录', breadcrumb: '题库练习' },
      },
      {
        // 私人材料与公开题库刻意走两条路由、两个接口。
        // 合成一条用参数区分的话，任何一处传错参数都会让未核验、未授权的材料
        // 漏进公开路径——这种错误不会报错，只会安静地把内容发出去。
        path: 'practice/mine',
        name: 'practice-private-list',
        component: () => import('@/views/practice/PrivateMaterialView.vue'),
        meta: { title: '我的材料', breadcrumb: '题库练习' },
      },
      {
        path: 'practice/mine/:slug',
        name: 'practice-private-question',
        component: () => import('@/views/practice/PracticeQuestionView.vue'),
        meta: { title: '私人材料练习', breadcrumb: '我的材料' },
      },
      {
        path: 'practice/attempts/:id',
        name: 'practice-attempt',
        component: () => import('@/views/practice/AttemptDetailView.vue'),
        meta: { title: '练习记录详情', breadcrumb: '我的练习记录' },
      },
      {
        path: 'dev-env',
        name: 'dev-env',
        component: () => import('@/views/DevEnvView.vue'),
        meta: { title: '环境自检', breadcrumb: '开发工具' },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    component: () => import('@/views/NotFoundView.vue'),
    meta: { title: '页面不存在', breadcrumb: '404' },
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

router.afterEach((to) => {
  const title = to.meta.title as string | undefined
  document.title = title ? `${title}｜译练 CET` : '译练 CET'
})

export default router
