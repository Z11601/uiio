<template>
  <div class="app">
    <!-- 导航栏 -->
    <el-container>
      <!-- 条件显示导航栏 -->
      <el-header v-if="!$route.meta.hideNavbar" height="60px">
        <div class="header-content">
          <div class="logo">
            <router-link to="/">
              <h1>贵州中医药大学二手交易平台</h1>
            </router-link>
          </div>
          <div class="nav">
            <el-menu :default-active="activeIndex" mode="horizontal" background-color="#fff" text-color="#333" active-text-color="#409EFF">
              <el-menu-item index="1">
                <router-link to="/">首页</router-link>
              </el-menu-item>
              <el-menu-item index="2">
                <router-link to="/publish">发布商品</router-link>
              </el-menu-item>
              <el-menu-item index="3">
                <router-link to="/my-products">我的商品</router-link>
              </el-menu-item>
              <el-menu-item index="4">
                <router-link to="/chat-list">
                  聊天列表
                  <el-badge v-if="totalUnreadCount > 0" :value="totalUnreadCount" class="message-badge" />
                </router-link>
              </el-menu-item>
              <el-menu-item index="5">
                <router-link to="/messages">
                  消息中心
                  <el-badge v-if="totalUnreadCount > 0" :value="totalUnreadCount" class="message-badge" />
                </router-link>
              </el-menu-item>
            </el-menu>
          </div>
          <div class="user-info">
            <template v-if="isLoggedIn">
              <el-dropdown>
                <span class="el-dropdown-link">
                  {{ userInfo.student_id }} <el-icon class="el-icon--right"><arrow-down /></el-icon>
                </span>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item @click="logout">退出登录</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </template>
            <template v-else>
              <el-button type="primary" @click="goToLogin">登录</el-button>
            </template>
          </div>
        </div>
      </el-header>
      
      <!-- 主要内容区 -->
      <el-main>
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
      
      <!-- 页脚 -->
      <el-footer v-if="!$route.meta.hideNavbar" height="80px">
        <div class="footer-content">
          <p>© 2024 贵州中医药大学二手交易平台 - 仅供在校学生使用</p>
        </div>
      </el-footer>
    </el-container>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

export default {
  name: 'App',
  setup() {
    const router = useRouter()
    const isLoggedIn = ref(false)
    const userInfo = reactive({})
    const activeIndex = ref('1')
    const totalUnreadCount = ref(0)
    
    // 监听路由变化，更新导航栏激活状态
    router.afterEach((to) => {
      if (to.path === '/') {
        activeIndex.value = '1'
      } else if (to.path === '/publish') {
        activeIndex.value = '2'
      } else if (to.path === '/my-products') {
        activeIndex.value = '3'
      } else if (to.path === '/chat-list') {
        activeIndex.value = '4'
      } else if (to.path === '/messages') {
        activeIndex.value = '5'
      }
    })
    
    // 检查登录状态
    const checkLoginStatus = async () => {
      const token = localStorage.getItem('access_token')
      if (token) {
        try {
          const response = await axios.get('/api/auth/me/')
          Object.assign(userInfo, response.data)
          isLoggedIn.value = true
          // 登录后获取未读消息数
          fetchUnreadMessageCount()
        } catch (error) {
          // Token无效，清除本地存储
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          isLoggedIn.value = false
          totalUnreadCount.value = 0
        }
      }
    }
    
    // 获取未读消息总数
    const fetchUnreadMessageCount = async () => {
      const token = localStorage.getItem('access_token')
      if (!token) {
        totalUnreadCount.value = 0
        return
      }
      
      try {
        const response = await axios.get('/api/conversations/', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        })
        
        // 计算总未读消息数
        const total = response.data.reduce((sum, conv) => {
          return sum + (conv.unread_count || 0)
        }, 0)
        
        totalUnreadCount.value = total
      } catch (error) {
        console.error('获取未读消息数失败:', error)
        totalUnreadCount.value = 0
      }
    }
    
    // 退出登录
    const logout = () => {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      isLoggedIn.value = false
      Object.keys(userInfo).forEach(key => delete userInfo[key])
      router.push('/')
    }
    
    // 跳转到登录页面
    const goToLogin = () => {
      router.push('/login')
    }
    
    // 组件挂载时检查登录状态
    onMounted(() => {
      checkLoginStatus()
    })
    
    // 监听路由变化，更新活动菜单项
    const handleRouteChange = () => {
      const path = router.currentRoute.value.path
      if (path === '/') activeIndex.value = '1'
      else if (path === '/publish') activeIndex.value = '2'
      else if (path === '/my-products') activeIndex.value = '3'
      else if (path === '/messages') activeIndex.value = '5'
    }
    
    // 监听路由变化
    router.beforeEach(handleRouteChange)
    
    return {
      isLoggedIn,
      userInfo,
      activeIndex,
      totalUnreadCount,
      logout,
      goToLogin
    }
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  background-color: #f5f7fa;
}

.app {
  min-height: 100vh;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
  padding: 0 20px;
}

.logo h1 {
  font-size: 20px;
  font-weight: 600;
  color: #409EFF;
  margin: 0;
}

.nav {
  flex: 1;
  max-width: 500px;
  margin: 0 40px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.footer-content {
  text-align: center;
  padding: 20px 0;
  color: #909399;
  font-size: 14px;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
  .message-badge {
    margin-left: 5px;
  }
</style>