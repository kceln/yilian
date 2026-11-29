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
        path: 'practice-sessions',
        name: 'practice-sessions-home',
        component: () => import('@/views/practice/PracticeSessionHomeView.vue'),
        meta: { title: '真题专项练习', breadcrumb: '首页' },
      },
      {
        path: 'practice-sessions/session',
        name: 'practice-sessions-session',
        component: () => import('@/views/practice/PracticeSessionView.vue'),
        meta: { title: '专项练习答题', breadcrumb: '真题专项练习' },
      },
      {
        path: 'practice-sessions/result',
        name: 'practice-sessions-result',
        component: () => import('@/views/practice/PracticeSessionResultView.vue'),
        meta: { title: '专项练习结果', breadcrumb: '真题专项练习' },
      },
      {
        path: 'practice-sessions/history',
        name: 'practice-sessions-history',
        component: () => import('@/views/practice/PracticeSessionHistoryView.vue'),
        meta: { title: '专项练习历史', breadcrumb: '真题专项练习' },
      },
      {
        path: 'vocabulary',
        name: 'vocabulary',
        component: () => import('@/views/vocabulary/VocabularyListView.vue'),
        meta: { title: '重点词汇', breadcrumb: '首页' },
      },
      {
        path: 'vocabulary/:id',
        name: 'vocabulary-detail',
        component: () => import('@/views/vocabulary/VocabularyDetailView.vue'),
        meta: { title: '词汇详情', breadcrumb: '重点词汇' },
      },
      {
        path: 'study',
        name: 'study-center',
        component: () => import('@/views/study/StudyCenterView.vue'),
        meta: { title: '词汇学习中心', breadcrumb: '首页' },
      },
      {
        path: 'report',
        name: 'report',
        component: () => import('@/views/report/ReportView.vue'),
        meta: { title: '学习报告', breadcrumb: '首页' },
      },
      {
        path: 'recite',
        name: 'recite',
        component: () => import('@/views/study/ReciteView.vue'),
        meta: { title: '单词背诵', breadcrumb: '词汇学习中心' },
      },
      {
        path: 'drill',
        name: 'drill-home',
        component: () => import('@/views/drill/DrillHomeView.vue'),
        meta: { title: '词汇专项练习', breadcrumb: '词汇学习中心' },
      },
      {
        path: 'drill/session',
        name: 'drill-session',
        component: () => import('@/views/drill/DrillSessionView.vue'),
        meta: { title: '专项练习答题', breadcrumb: '词汇专项练习' },
      },
      {
        path: 'drill/result',
        name: 'drill-result',
        component: () => import('@/views/drill/DrillResultView.vue'),
        meta: { title: '练习结果', breadcrumb: '词汇专项练习' },
      },
      {
        path: 'drill/history',
        name: 'drill-history',
        component: () => import('@/views/drill/DrillHistoryView.vue'),
        meta: { title: '历史练习记录', breadcrumb: '词汇专项练习' },
      },
      {
        path: 'sentence',
        name: 'sentence-home',
        component: () => import('@/views/sentence/SentenceHomeView.vue'),
        meta: { title: '句子翻译练习', breadcrumb: '首页' },
      },
      {
        path: 'sentence/session',
        name: 'sentence-session',
        component: () => import('@/views/sentence/SentenceSessionView.vue'),
        meta: { title: '句子翻译答题', breadcrumb: '句子翻译练习' },
      },
      {
        path: 'sentence/result',
        name: 'sentence-result',
        component: () => import('@/views/sentence/SentenceResultView.vue'),
        meta: { title: '句子练习结果', breadcrumb: '句子翻译练习' },
      },
      {
        path: 'sentence/history',
        name: 'sentence-history',
        component: () => import('@/views/sentence/SentenceHistoryView.vue'),
        meta: { title: '句子练习历史', breadcrumb: '句子翻译练习' },
      },
      {
        path: 'wrongbook',
        name: 'wrongbook',
        component: () => import('@/views/study/WrongBookView.vue'),
        meta: { title: '错词本', breadcrumb: '词汇学习中心' },
      },
      {
        path: 'weakness',
        name: 'weakness',
        component: () => import('@/views/study/WeaknessView.vue'),
        meta: { title: '薄弱词汇', breadcrumb: '词汇学习中心' },
      },
      {
        path: 'review',
        name: 'review-center',
        component: () => import('@/views/study/ReviewCenterView.vue'),
        meta: { title: '待复习', breadcrumb: '词汇学习中心' },
      },
      {
        path: 'mastered',
        name: 'mastered',
        component: () => import('@/views/study/MasteredView.vue'),
        meta: { title: '已掌握', breadcrumb: '词汇学习中心' },
      },
      {
        path: 'fuzzy',
        name: 'fuzzy',
        component: () => import('@/views/study/FuzzyView.vue'),
        meta: { title: '模糊词汇', breadcrumb: '词汇学习中心' },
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
    path: '/admin',
    component: () => import('@/layouts/AdminLayout.vue'),
    children: [
      {
        path: 'login',
        name: 'admin-login',
        component: () => import('@/views/admin/AdminLoginView.vue'),
        meta: { title: '管理后台登录' },
      },
      {
        path: '',
        name: 'admin-dashboard',
        component: () => import('@/views/admin/AdminDashboardView.vue'),
        meta: { title: '内容管理后台' },
      },
      {
        path: 'vocabulary',
        name: 'admin-vocabulary',
        component: () => import('@/views/admin/AdminVocabularyListView.vue'),
        meta: { title: '词汇管理' },
      },
      {
        path: 'vocabulary/:id',
        name: 'admin-vocabulary-edit',
        component: () => import('@/views/admin/AdminVocabularyEditView.vue'),
        meta: { title: '词汇编辑' },
      },
      {
        path: 'sources',
        name: 'admin-sources',
        component: () => import('@/views/admin/AdminSourceView.vue'),
        meta: { title: '来源管理' },
      },
      {
        path: 'logs',
        name: 'admin-logs',
        component: () => import('@/views/admin/AdminAuditLogView.vue'),
        meta: { title: '审核日志' },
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
