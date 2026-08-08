import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import LoginView from '@/views/LoginView.vue'
import AdminView from '@/views/AdminView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: LoginView,
    },
    {
      path: '/home',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/admin',
      name: 'admin',
      component: AdminView,
    },
    {
      path: '/',
      redirect: '/login'   // 根路径重定向到登录页
    }
  ],
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const sessionId = localStorage.getItem('sessionId')
  const userRole = localStorage.getItem('userRole')
  const isLoggedIn = !!sessionId
  
  // 已登录访问登录页 → 跳转首页
  if (to.path === '/login' && isLoggedIn) {
    if (userRole === 'admin') {
      next('/admin')
    } else {
      next('/home')
    }
    return
  }
  
  // 未登录访问需要登录的页面 → 跳转登录页
  if (to.path !== '/login' && !isLoggedIn) {
    next('/login')
    return
  }
  
  // 非管理员访问/admin → 跳转首页
  if (to.path === '/admin' && userRole !== 'admin') {
    next('/home')
    return
  }
  
  next()
})

export default router