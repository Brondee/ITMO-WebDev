import { createRouter, createWebHistory } from 'vue-router'
import { restoreSession, session, isStaff, clearSession } from '@/api/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  scrollBehavior: () => ({ top: 0 }),
  routes: [
    {
      path: '/login',
      component: () => import('@/views/AuthView.vue'),
      meta: { public: true, title: 'Вход' },
    },
    {
      path: '/register',
      component: () => import('@/views/AuthView.vue'),
      meta: { public: true, title: 'Регистрация' },
    },
    { path: '/', component: () => import('@/views/HomeView.vue'), meta: { title: 'Обзор клуба' } },
    ...['clubs', 'climbers', 'mountains'].map((resource) => ({
      path: `/${resource}`,
      component: () => import('@/views/DirectoryView.vue'),
      props: { resource },
      meta: {
        title: {
          clubs: 'Альпинистские клубы',
          climbers: 'Альпинисты',
          mountains: 'Горные вершины',
        }[resource],
      },
    })),
    {
      path: '/ascents',
      component: () => import('@/views/AscentsView.vue'),
      meta: { title: 'Восхождения' },
    },
    {
      path: '/ascents/new',
      component: () => import('@/views/AscentFormView.vue'),
      meta: { staff: true, title: 'Новое восхождение' },
    },
    {
      path: '/ascents/:id/edit',
      component: () => import('@/views/AscentFormView.vue'),
      meta: { staff: true, title: 'Планирование восхождения' },
    },
    {
      path: '/ascents/:id/results',
      component: () => import('@/views/ResultsView.vue'),
      meta: { staff: true, title: 'Результаты восхождения' },
    },
    {
      path: '/ascents/:id',
      component: () => import('@/views/AscentDetailView.vue'),
      meta: { title: 'Карточка восхождения' },
    },
    {
      path: '/analytics',
      component: () => import('@/views/AnalyticsView.vue'),
      meta: { title: 'Аналитические запросы' },
    },
    {
      path: '/reports',
      component: () => import('@/views/ReportView.vue'),
      meta: { title: 'Отчёт по восхождениям' },
    },
    {
      path: '/profile',
      component: () => import('@/views/ProfileView.vue'),
      meta: { title: 'Учётная запись' },
    },
    {
      path: '/hi',
      component: () => import('@/components/Hello.vue'),
      meta: { public: true, title: 'Первый компонент' },
    },
    {
      path: '/warriors',
      component: () => import('@/views/WarriorsView.vue'),
      meta: { title: 'Практика 4.2' },
    },
    {
      path: '/:pathMatch(.*)*',
      component: () => import('@/views/NotFoundView.vue'),
      meta: { public: true, title: 'Страница не найдена' },
    },
  ],
})

router.beforeEach(async (to) => {
  await restoreSession()
  if (!to.meta.public && !session.user) return { path: '/login', query: { next: to.fullPath } }
  if (to.meta.staff && !isStaff.value) return '/'
  if (session.user && ['/login', '/register'].includes(to.path)) return '/'
})
router.afterEach((to) => {
  document.title = `${to.meta.title} — Высота`
})
window.addEventListener('session-expired', () => {
  clearSession()
  if (!router.currentRoute.value.meta.public)
    router.replace({ path: '/login', query: { expired: '1' } })
})
export default router
