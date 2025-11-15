import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/HomeView.vue'),
    meta: { title: '首页 - 贵州中医药大学二手交易平台' }
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/LoginPage.vue'),
    meta: {
      title: '登录 - 贵州中医药大学二手交易平台',
      hideNavbar: true // 登录页面隐藏导航栏
    }
  },
  {
    path: '/publish',
    name: 'Publish',
    component: () => import('../views/PublishView.vue'),
    meta: { 
      title: '发布商品 - 贵州中医药大学二手交易平台',
      requiresAuth: true 
    }
  },
  {
    path: '/my-products',
    name: 'MyProducts',
    component: () => import('../views/MyProductsView.vue'),
    meta: { 
      title: '我的商品 - 贵州中医药大学二手交易平台',
      requiresAuth: true 
    }
  },
  {    path: '/messages',    name: 'MessageCenter',    component: () => import('../views/MessagesView.vue'),    meta: {      title: '消息中心 - 贵州中医药大学二手交易平台',      requiresAuth: true    }  },
  {
    path: '/chat-list',
    name: 'ChatList',
    component: () => import('../views/ChatListView.vue'),
    meta: { 
      title: '聊天列表 - 贵州中医药大学二手交易平台',
      requiresAuth: true 
    }
  },
  {
    path: '/product/:id',
    name: 'ProductDetail',
    component: () => import('../views/ProductDetailView.vue'),
    props: true,
    meta: { title: '商品详情 - 贵州中医药大学二手交易平台' }
  },
  {
    path: '/api-test',
    name: 'ApiTest',
    component: () => import('../views/ApiTestView.vue'),
    meta: { title: 'API测试 - 贵州中医药大学二手交易平台' }
  },
  {
    path: '/edit-product/:id',
    name: 'EditProduct',
    component: () => import('../views/EditProductView.vue'),
    props: true,
    meta: { 
      title: '编辑商品 - 贵州中医药大学二手交易平台',
      requiresAuth: true 
    }
  },
  {
    // 捕获所有未匹配的路由
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('../views/NotFoundView.vue'),
    meta: { title: '页面未找到' }
  }
]

const router = createRouter({
  // 使用createWebHashHistory替代createWebHistory，这样在静态服务器上也能正常工作
  history: createWebHashHistory(),
  routes
})

// 路由守卫 - 处理权限控制
router.beforeEach((to, from, next) => {
  // 设置页面标题
  if (to.meta.title) {
    document.title = to.meta.title
  }
  
  // 检查是否需要登录
  if (to.meta.requiresAuth) {
    // 获取token检查登录状态
    const token = localStorage.getItem('access_token')
    if (!token) {
      // 未登录，重定向到登录页面，并记录当前路径以便登录后返回
      next({
        path: '/login',
        query: { redirect: to.fullPath }
      })
    } else {
      // 已登录，允许访问
      next()
    }
  } else {
    // 不需要登录的页面，直接放行
    next()
  }
})

export default router