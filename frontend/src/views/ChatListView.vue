<template>
  <div class="chat-list-view">
    <el-card class="chat-list-card">
      <template #header>
        <div class="card-header">
          <h2>聊天列表</h2>
          <div class="header-actions">
            <el-button type="primary" size="small" @click="refreshConversations">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </div>
      </template>

      <!-- 错误提示 -->
      <el-alert 
        v-if="error" 
        :title="error" 
        type="error" 
        show-icon 
        :closable="true" 
        @close="error = ''"
        class="error-alert"
      />
      
      <!-- 全局未读消息统计 -->
      <div v-if="totalUnread > 0" class="total-unread-banner">
        <el-icon class="unread-icon"><Bell /></el-icon>
        <span>您有 {{ totalUnread }} 条未读消息</span>
        <el-button type="text" @click="markAllAsRead">全部标记已读</el-button>
      </div>
      
      <!-- 加载状态 -->
      <el-skeleton 
        v-if="loading" 
        :rows="5" 
        animated 
        class="loading-skeleton"
      />
      
      <!-- 空状态 -->
      <div v-else-if="conversations.length === 0" class="empty-state">
        <el-empty 
          description="暂无对话" 
          image-size="120"
        >
          <template #description>
            <p>开始与其他用户交流吧</p>
          </template>
        </el-empty>
      </div>
      
      <!-- 会话列表 -->
      <div v-else class="conversation-list">
        <div 
          v-for="conversation in conversations" 
          :key="conversation.id" 
          class="conversation-item"
          :class="{ 'unread': conversation.unreadCount > 0 }"
          @click="openChat(conversation)"
        >
          <div class="conversation-avatar">
            <el-avatar 
              :size="56" 
              :class="{ 'unread-avatar': conversation.unreadCount > 0 }"
              :src="conversation.avatarUrl || ''"
              :alt="conversation.otherUserName"
            >
              {{ conversation.otherUserInitial }}
            </el-avatar>
            <span v-if="conversation.unreadCount > 0" class="unread-dot"></span>
          </div>
          <div class="conversation-info">
            <div class="conversation-header">
              <div class="user-info">
                <span class="conversation-name">{{ conversation.otherUserName }}</span>
                <span v-if="conversation.productTitle" class="product-title">{{ conversation.productTitle }}</span>
              </div>
              <div class="conversation-meta">
                <span class="conversation-time">{{ formatTime(conversation.lastMessageTime) }}</span>
                <span v-if="conversation.unreadCount > 0" class="unread-badge">{{ conversation.unreadCount }}</span>
              </div>
            </div>
            <div class="conversation-preview">
              <el-tooltip :content="conversation.lastMessage" placement="top">
                <span class="preview-text">{{ conversation.lastMessage }}</span>
              </el-tooltip>
            </div>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Bell, Refresh } from '@element-plus/icons-vue'
import { ElMessage, ElNotification } from 'element-plus'
import axios from 'axios'

export default {
  name: 'ChatListView',
  components: {
    Bell,
    Refresh
  },
  setup() {
    const router = useRouter()
    const conversations = ref([])
    const loading = ref(false)
    const error = ref('')
    
    // 计算总未读消息数
    const totalUnread = computed(() => {
      return conversations.value.reduce((sum, conv) => sum + conv.unreadCount, 0)
    })
    
    // 格式化时间
    const formatTime = (timeString) => {
      if (!timeString) return ''
      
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
    const openChat = async (conversation) => {
      try {
        // 标记为已读
        if (conversation.unreadCount > 0) {
          await markConversationAsRead(conversation.id)
          conversation.unreadCount = 0
          ElNotification.success({
            title: '提示',
            message: `已将与${conversation.otherUserName}的对话标记为已读`
          })
        }
        
        // 如果未来有聊天页面，可以在这里添加路由跳转
        ElMessage.info(`进入与${conversation.otherUserName}的聊天`)
        
        // 记录当前选中的会话
        console.log('打开会话:', conversation)
        
        // 示例：未来可以跳转到聊天详情页
        // router.push({ path: '/chat', query: { conversationId: conversation.id } })
      } catch (err) {
        console.error('打开会话失败:', err)
        ElMessage.error('操作失败，请稍后重试')
      }
    }
    
    // 标记会话为已读
    const markConversationAsRead = async (conversationId) => {
      try {
        const token = localStorage.getItem('access_token')
        if (!token) {
          router.push('/login')
          return
        }
        
        await axios.put(
          `/api/conversations/${conversationId}/read/`,
          {},
          {
            headers: {
              'Authorization': `Bearer ${token}`
            }
          }
        )
      } catch (err) {
        console.error('标记会话已读失败:', err)
        throw err
      }
    }
    
    // 全部标记为已读
    const markAllAsRead = async () => {
      try {
        // 获取所有未读会话
        const unreadConversations = conversations.value.filter(conv => conv.unreadCount > 0)
        if (unreadConversations.length === 0) {
          ElMessage.info('没有未读消息')
          return
        }
        
        loading.value = true
        
        // 并行标记所有会话为已读
        await Promise.all(
          unreadConversations.map(conv => markConversationAsRead(conv.id))
        )
        
        // 更新本地未读数
        conversations.value.forEach(conv => {
          conv.unreadCount = 0
        })
        
        ElNotification.success({
          title: '成功',
          message: '已将所有消息标记为已读'
        })
      } catch (err) {
        console.error('全部标记已读失败:', err)
        ElMessage.error('操作失败，请稍后重试')
      } finally {
        loading.value = false
      }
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
          const isInitiator = conv.initiator && 
                            (conv.initiator.id === response.data[0]?.current_user_id || 
                             (window.currentUserId && conv.initiator.id === window.currentUserId))
          const otherUser = isInitiator ? conv.recipient : conv.initiator
          
          return {
            id: conv.id,
            otherUserId: otherUser?.id || '',
            otherUserName: otherUser?.username || 
                          (otherUser ? `${otherUser.first_name || ''}${otherUser.last_name || ''}` : '未知用户'),
            otherUserInitial: (otherUser?.username || 
                             (otherUser ? `${otherUser.first_name || ''}${otherUser.last_name || ''}` : '未'))[0],
            avatarUrl: otherUser?.avatar || '',
            lastMessage: conv.last_message ? conv.last_message.content : '暂无消息',
            lastMessageTime: conv.last_message ? conv.last_message.created_at : conv.created_at,
            unreadCount: conv.unread_count || 0,
            productId: conv.product ? conv.product.id : null,
            productTitle: conv.product ? conv.product.title : '未知商品'
          }
        })
        
        // 按最后消息时间排序，最新的在前
        conversations.value.sort((a, b) => {
          return new Date(b.lastMessageTime) - new Date(a.lastMessageTime)
        })
        
        // 如果有未读消息，显示通知
        if (totalUnread.value > 0) {
          ElNotification.info({
            title: '新消息',
            message: `您有 ${totalUnread.value} 条未读消息`
          })
        }
      } catch (err) {
        console.error('获取会话数据失败:', err)
        error.value = err.response?.data?.detail || '获取会话数据失败，请稍后重试'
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
    
    // 刷新会话列表
    const refreshConversations = () => {
      fetchConversations()
    }
    
    // 添加一些模拟数据用于演示
    const addMockData = () => {
      // 仅在开发环境且未获取到真实数据时使用
      if (process.env.NODE_ENV === 'development' && conversations.value.length === 0) {
        conversations.value = [
          {
            id: 1,
            otherUserId: 2,
            otherUserName: '张三',
            otherUserInitial: '张',
            avatarUrl: '',
            lastMessage: '这个商品还能便宜点吗？',
            lastMessageTime: new Date(Date.now() - 1000 * 60 * 10).toISOString(),
            unreadCount: 2,
            productId: 1,
            productTitle: 'JavaScript高级程序设计'
          },
          {
            id: 2,
            otherUserId: 3,
            otherUserName: '李四',
            otherUserInitial: '李',
            avatarUrl: '',
            lastMessage: '好的，我明天来取',
            lastMessageTime: new Date(Date.now() - 1000 * 60 * 60 * 2).toISOString(),
            unreadCount: 0,
            productId: 2,
            productTitle: 'Vue.js实战'
          },
          {
            id: 3,
            otherUserId: 4,
            otherUserName: '王五',
            otherUserInitial: '王',
            avatarUrl: '',
            lastMessage: '商品还在吗？',
            lastMessageTime: new Date(Date.now() - 1000 * 60 * 60 * 24).toISOString(),
            unreadCount: 1,
            productId: 3,
            productTitle: 'React权威指南'
          }
        ]
      }
    }
    
    onMounted(async () => {
      await fetchConversations()
      addMockData()
    })
    
    return {
      conversations,
      loading,
      error,
      totalUnread,
      formatTime,
      openChat,
      markAllAsRead,
      refreshConversations
    }
  }
}
</script>

<style scoped>
.chat-list-view {
  padding: 20px;
  min-height: 100vh;
  background-color: #f5f7fa;
}

.chat-list-card {
  max-width: 800px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2 {
  margin: 0;
  color: #303133;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.error-alert {
  margin-bottom: 15px;
}

.total-unread-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 15px;
  background-color: #fdf6ec;
  border: 1px solid #faecd8;
  border-radius: 4px;
  margin-bottom: 20px;
  color: #e6a23c;
}

.unread-icon {
  margin-right: 8px;
}

.empty-state {
  padding: 80px 20px;
  text-align: center;
}

.loading-skeleton {
  padding: 20px;
}

/* 会话列表样式 */
.conversation-list {
  max-height: calc(100vh - 300px);
  overflow-y: auto;
}

.conversation-item {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
  transition: all 0.2s ease;
  background-color: #fff;
}

.conversation-item:hover {
  background-color: #f5f7fa;
  transform: translateX(2px);
}

.conversation-item.unread {
  background-color: #f8f9ff;
}

.conversation-avatar {
  position: relative;
  margin-right: 16px;
}

.unread-avatar {
  border: 2px solid #409eff;
}

.unread-dot {
  position: absolute;
  top: 0;
  right: 0;
  width: 12px;
  height: 12px;
  background-color: #f56c6c;
  border-radius: 50%;
  border: 2px solid #fff;
}

.conversation-info {
  flex: 1;
  min-width: 0;
}

.conversation-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8px;
}

.user-info {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
}

.conversation-name {
  font-weight: 600;
  color: #303133;
  font-size: 16px;
  margin-right: 10px;
}

.product-title {
  font-size: 13px;
  color: #909399;
  background-color: #f2f6fc;
  padding: 2px 8px;
  border-radius: 10px;
  margin-top: 2px;
}

.conversation-meta {
  display: flex;
  align-items: center;
  gap: 10px;
}

.conversation-time {
  font-size: 12px;
  color: #909399;
}

.unread-badge {
  background-color: #f56c6c;
  color: white;
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 10px;
  min-width: 20px;
  text-align: center;
  font-weight: 500;
}

.conversation-preview {
  display: flex;
  align-items: center;
}

.preview-text {
  font-size: 14px;
  color: #606266;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  flex: 1;
  line-height: 1.5;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .chat-list-view {
    padding: 10px;
  }
  
  .conversation-item {
    padding: 12px;
  }
  
  .conversation-avatar .el-avatar {
    width: 48px !important;
    height: 48px !important;
    line-height: 48px !important;
  }
  
  .conversation-name {
    font-size: 15px;
  }
  
  .product-title {
    font-size: 12px;
  }
}

/* 滚动条样式 */
.conversation-list::-webkit-scrollbar {
  width: 6px;
}

.conversation-list::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.conversation-list::-webkit-scrollbar-thumb {
  background: #c0c4cc;
  border-radius: 3px;
}

.conversation-list::-webkit-scrollbar-thumb:hover {
  background: #909399;
}
</style>