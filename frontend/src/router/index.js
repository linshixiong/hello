import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/Home.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { guest: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { guest: true }
  },
  {
    path: '/forgot-password',
    name: 'ForgotPassword',
    component: () => import('@/views/ForgotPassword.vue'),
    meta: { guest: true }
  },
  {
    path: '/reset-password',
    name: 'ResetPassword',
    component: () => import('@/views/ResetPassword.vue'),
    meta: { guest: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/Profile.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/settings',
    name: 'Settings',
    component: () => import('@/views/Settings.vue'),
    meta: { requiresAuth: true }
  },
  // 博客路由
  {
    path: '/blog',
    name: 'Blog',
    component: () => import('@/views/blog/ArticleList.vue')
  },
  {
    path: '/blog/article/:id',
    name: 'ArticleDetail',
    component: () => import('@/views/blog/ArticleDetail.vue')
  },
  {
    path: '/blog/write',
    name: 'WriteArticle',
    component: () => import('@/views/blog/WriteArticle.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/blog/edit/:id',
    name: 'EditArticle',
    component: () => import('@/views/blog/WriteArticle.vue'),
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  const userStore = useUserStore()
  
  // 初始化用户信息
  if (!userStore.user && userStore.token) {
    await userStore.fetchUserInfo()
  }
  
  const isLoggedIn = userStore.isLoggedIn
  
  // 需要登录的页面
  if (to.meta.requiresAuth && !isLoggedIn) {
    return next('/login')
  }
  
  // 游客页面（登录后不能访问）
  if (to.meta.guest && isLoggedIn) {
    return next('/')
  }
  
  next()
})

export default router
