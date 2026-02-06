import router from './router'
import NProgress from 'nprogress' // Progress 进度条
import 'nprogress/nprogress.css' // Progress 进度条样式
import { getToken } from '@/utils/auth' // 从cookie中获取token
import store from './store' // 导入store

// 添加调试信息
console.log('正在加载路由守卫')

const whiteList = ['/login', '/register'] // 不重定向白名单，只允许登录和注册页面

router.beforeEach((to, from, next) => {
  // 添加调试信息
  console.log('路由守卫触发，当前路径：', to.path)
  console.log('来源路径：', from.path)
  
  NProgress.start()
  
  // 获取token
  const hasToken = getToken()
  // 添加调试信息
  console.log('是否有token：', !!hasToken)
  
  if (hasToken) {
    // 添加调试信息
    console.log('已登录，继续访问')
    
    if (to.path === '/login') {
      // 添加调试信息
      console.log('已登录，访问登录页，重定向到首页')
      next({ path: '/index' })
      NProgress.done()
    } else {
      // 检查是否需要管理员权限
      if (to.meta.requireAdmin) {
        // 添加调试信息
        console.log('需要管理员权限，检查用户权限级别')
        console.log('当前用户权限级别：', store.state.user.permission_level)
        
        // 检查用户权限级别
        if (store.state.user.permission_level === 2) {
          // 添加调试信息
          console.log('用户是管理员，放行')
          next()
        } else {
          // 添加调试信息
          console.log('用户不是管理员，重定向到未授权页面')
          next('/unauthorized')
          NProgress.done()
        }
      } else {
        // 添加调试信息
        console.log('不需要管理员权限，放行')
        next()
      }
    }
  } else {
    // 添加调试信息
    console.log('未登录，检查是否在白名单中')
    
    if (whiteList.indexOf(to.path) !== -1) {
      // 添加调试信息
      console.log('未登录，访问白名单页面，放行')
      next()
    } else {
      // 添加调试信息
      console.log('未登录，访问非白名单页面，重定向到登录页面')
      next('/login') // 未登录用户访问任何页面都重定向到登录页
      NProgress.done()
    }
  }
})

router.afterEach(() => {
  // 添加调试信息
  console.log('路由守卫执行完毕')
  
  NProgress.done() // 结束Progress
})