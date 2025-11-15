<template>
  <div class="message-center-view">
    <el-card class="message-card">
      <template #header>
        <div class="card-header">
          <span>消息中心</span>
        </div>
      </template>

      <!-- 错误提示 -->
      <el-alert 
        v-if="error" 
        :title="error" 
        type="error" 
        show-icon 
        :closable="false" 
        class="error-alert"
      />

      <!-- 消息选项卡 -->
      <el-tabs v-model="activeTab">
        <el-tab-pane label="会话列表" name="conversations">
          <!-- 加载状态 -->
          <el-skeleton 
            v-if="loading" 
            :rows="5" 
            animated 
            class="loading-skeleton"
          />
          
          <!-- 空状态 -->
          <div v-else-if="conversations.length === 0" class="empty-message">
            <el-empty description="暂无会话" />
          </div>
          
          <!-- 会话列表 -->
          <div v-else class="conversation-list">
            <div 
              v-for="conversation in conversations" 
              :key="conversation.id" 
              class="conversation-item"
              @click="openChat(conversation)"
            >
              <div class="conversation-avatar">
                <el-avatar :size="48" :class="{ 'unread-avatar': conversation.unreadCount > 0 }">
                  {{ conversation.otherUserInitial }}
                </el-avatar>
              </div>
              <div class="conversation-info">
                <div class="conversation-header">
                  <div>
                    <span class="conversation-name">{{ conversation.otherUserName }}</span>
                    <span v-if="conversation.productTitle" class="product-title">{{ conversation.productTitle }}</span>
                  </div>
                  <span class="conversation-time">{{ formatTime(conversation.lastMessageTime) }}</span>
                </div>
                <div class="conversation-preview">
                  <span class="preview-text">{{ conversation.lastMessage }}</span>
                  <span v-if="conversation.unreadCount > 0" class="unread-badge">{{ conversation.unreadCount }}</span>
                </div>
              </div>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="系统通知" name="notifications">
          <div v-if="notifications.length === 0" class="empty-message">
            <el-empty description="暂无通知" />
          </div>
          <div v-else class="notification-list">
            <div 
              v-for="notification in notifications" 
              :key="notification.id" 
              class="notification-item"
            >
              <div class="notification-icon">
                <el-icon v-if="notification.type === 'order'" class="icon-order"><ShoppingCart /></el-icon>
                <el-icon v-else-if="notification.type === 'system'" class="icon-system"><Bell /></el-icon>
                <el-icon v-else class="icon-info"><InfoFilled /></el-icon>
              </div>
              <div class="notification-content">
                <div class="notification-title">{{ notification.title }}</div>
                <div class="notification-body">{{ notification.content }}</div>
                <div class="notification-time">{{ formatTime(notification.createdAt) }}</div>
              </div>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ShoppingCart, Bell, InfoFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

export default {
  name: 'MessageCenterView',
  components: {
    ShoppingCart,
    Bell,
    InfoFilled
  },
  setup() {
    const router = useRouter()
    const activeTab = ref('conversations')
    const conversations = ref([])
    const loading = ref(false)
    const error = ref('')
    
    // 模拟通知数据
    const notifications = ref([
      {
        id: 1,
        type: 'order',
        title: '商品已售出',
        content: '您的《JavaScript高级程序设计》已被购买，请及时发货。',
        createdAt: '2024-01-15T10:00:00'
      },
      {
        id: 2,
        type: 'system',
        title: '系统维护通知',
        content: '系统将于今晚22:00-23:00进行维护，请提前保存您的操作。',
        createdAt: '2024-01-15T08:30:00'
      },
      {
        id: 3,
        type: 'info',
        title: '账号安全提醒',
        content: '您的账号已在新设备上登录，请确认是您本人操作。',
        createdAt: '2024-01-14T20:15:00'
      }
    ])
    
    // 格式化时间
    const formatTime = (timeString) => {
      const date = new Date(timeString)
      const now = new Date()
      const diffMs = now - date
      const diffMins = Math.floor(diffMs / (1000 * 60))
      const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
      const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))
      
      if (diffMins < 60) {
        return `${diffMins}分钟前`
      } else if (diffHours < 24) {
        return `${diffHours}小时前`
      } else if (diffDays < 7) {
        return `${diffDays}天前`
      } else {
        return date.toLocaleDateString('zh-CN')
      }
    }
    
    // 打开聊天窗口
    const openChat = (conversation) => {
      // 清除未读数
      conversation.unreadCount = 0
      
      // 如果未来有聊天页面，可以在这里添加路由跳转
      // 目前先显示提示信息
      ElMessage.info('进入与' + conversation.otherUserName + '的聊天')
      
      // 记录当前选中的会话
      console.log('打开会话:', conversation)
    }
    
    // 获取会话数据
    const fetchConversations = async () => {
      loading.value = true
      error.value = ''
      try {
        const token = localStorage.getItem('access_token')
        if (!token) {
          router.push('/login')
          return
        }
        
        const response = await axios.get('/api/conversations/', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        })
        
        // 转换后端数据为前端需要的格式
        conversations.value = response.data.map(conv => {
          // 判断对方用户信息
          const isInitiator = conv.initiator.id === response.data[0].current_user_id || 
                             (conv.initiator && window.currentUserId && conv.initiator.id === window.currentUserId)
          const otherUser = isInitiator ? conv.recipient : conv.initiator
          
          return {
            id: conv.id,
            otherUserId: otherUser.id,
            otherUserName: otherUser.username || `${otherUser.first_name}${otherUser.last_name}` || '用户',
            otherUserInitial: (otherUser.username || `${otherUser.first_name}${otherUser.last_name}` || '用')[0],
            lastMessage: conv.last_message ? conv.last_message.content : '暂无消息',
            lastMessageTime: conv.last_message ? conv.last_message.created_at : conv.created_at,
            unreadCount: conv.unread_count || 0,
            productId: conv.product ? conv.product.id : null,
            productTitle: conv.product ? conv.product.title : '未知商品'
          }
        })
      } catch (err) {
        console.error('获取会话数据失败:', err)
        error.value = '获取会话数据失败，请稍后重试'
        // 如果是认证错误，重定向到登录页
        if (err.response && err.response.status === 401) {
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          router.push('/login')
        }
      } finally {
        loading.value = false
      }
    }
    
    onMounted(() => {
      fetchConversations()
    })
    
    return {
      activeTab,
      conversations,
      notifications,
      formatTime,
      openChat
    }
  }
}
</script>

<style scoped>
.message-center-view {
  padding: 20px;
}

.message-card {
  max-width: 800px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.empty-message {
  padding: 60px 20px;
  text-align: center;
}

.error-alert {
  margin-bottom: 20px;
}

.loading-skeleton {
  padding: 20px;
}

.unread-avatar {
  border: 2px solid #f56c6c;
}

.product-title {
  font-size: 12px;
  color: #909399;
  margin-left: 10px;
  font-weight: normal;
}

/* 会话列表样式 */
.conversation-list {
  max-height: 600px;
  overflow-y: auto;
}

.conversation-item {
  display: flex;
  align-items: center;
  padding: 15px;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
  transition: background-color 0.2s;
}

.conversation-item:hover {
  background-color: #f5f7fa;
}

.conversation-avatar {
  margin-right: 15px;
}

.conversation-info {
  flex: 1;
  min-width: 0;
}

.conversation-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
}

.conversation-name {
  font-weight: 500;
  color: #303133;
}

.conversation-time {
  font-size: 12px;
  color: #909399;
}

.conversation-preview {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.preview-text {
  font-size: 14px;
  color: #606266;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  flex: 1;
  margin-right: 10px;
}

.unread-badge {
  background-color: #f56c6c;
  color: white;
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 10px;
  min-width: 20px;
  text-align: center;
}

/* 通知列表样式 */
.notification-list {
  max-height: 600px;
  overflow-y: auto;
}

.notification-item {
  display: flex;
  padding: 15px;
  border-bottom: 1px solid #f0f0f0;
}

.notification-icon {
  margin-right: 15px;
  font-size: 24px;
  flex-shrink: 0;
}

.icon-order {
  color: #67c23a;
}

.icon-system {
  color: #f56c6c;
}

.icon-info {
  color: #409eff;
}

.notification-content {
  flex: 1;
}

.notification-title {
  font-weight: 500;
  color: #303133;
  margin-bottom: 5px;
}

.notification-body {
  font-size: 14px;
  color: #606266;
  line-height: 1.5;
  margin-bottom: 5px;
}

.notification-time {
  font-size: 12px;
  color: #909399;
}
</style>