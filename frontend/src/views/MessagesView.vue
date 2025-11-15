<template>
  <div class="messages-view">
    <div v-if="loading" class="loading-container">
      <el-loading :fullscreen="true" text="加载中..." />
    </div>
    
    <div v-else class="messages-container">
      <div class="messages-header">
        <h1>消息中心</h1>
      </div>
      
      <div class="messages-content">
        <!-- 会话列表 -->
        <div class="conversations-list">
          <div v-if="conversations.length === 0" class="empty-conversations">
            <el-empty description="暂无消息" />
            <el-button type="primary" @click="goHome">去逛逛商品</el-button>
          </div>
          
          <div 
            v-for="conversation in conversations" 
            :key="conversation.id" 
            class="conversation-item"
            :class="{ 'active': activeConversationId === conversation.id }"
            @click="openConversation(conversation)"
          >
            <div class="conversation-avatar">
              <img 
                :src="getOtherUser(conversation).avatar || '/media/placeholder.png'" 
                alt="用户头像"
              />
            </div>
            
            <div class="conversation-info">
              <div class="conversation-header">
                <span class="user-name">{{ getOtherUser(conversation).student_id }}</span>
                <span class="message-time">{{ formatTime(conversation.updated_at) }}</span>
              </div>
              
              <div class="conversation-product">
                <el-tag size="small" effect="plain">{{ conversation.product.title }}</el-tag>
              </div>
              
              <div class="conversation-message">
                <span v-if="conversation.last_message && conversation.last_message.sender === currentUserId" class="sender-prefix">我: </span>
                <span class="message-content">{{ getLastMessageContent(conversation) }}</span>
              </div>
            </div>
            
            <div v-if="conversation.unread_count > 0" class="unread-badge">
              {{ conversation.unread_count }}
            </div>
          </div>
        </div>
        
        <!-- 聊天窗口 -->
        <div class="chat-panel" v-if="activeConversation">
          <ChatWindow
            v-model:visible="chatVisible"
            :conversation-id="activeConversation.id"
            :other-user="getOtherUser(activeConversation)"
            :product="activeConversation.product"
            @close="closeChat"
          />
        </div>
        
        <!-- 空状态 -->
        <div class="empty-chat-panel" v-else>
          <el-empty description="选择一个会话开始聊天" />
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import ChatWindow from '../components/ChatWindow.vue'
import { ElMessage } from 'element-plus'

export default {
  name: 'MessagesView',
  components: {
    ChatWindow
  },
  setup() {
    const router = useRouter()
    const conversations = ref([])
    const loading = ref(true)
    const activeConversationId = ref(null)
    const activeConversation = ref(null)
    const chatVisible = ref(true)
    const currentUserId = ref(localStorage.getItem('user_id') || null)
    
    // 获取当前用户ID
    const getCurrentUserId = () => {
      const userInfo = JSON.parse(localStorage.getItem('userInfo'))
      return userInfo ? userInfo.id : null
    }
    
    // 获取会话列表
    const fetchConversations = async () => {
      if (!isLoggedIn.value) {
        router.push('/login')
        return
      }
      
      loading.value = true
      currentUserId.value = getCurrentUserId()
      
      try {
        const config = {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('access_token')}`
          }
        }
        
        const response = await axios.get('/api/conversations/', config)
        conversations.value = response.data
        
        // 默认打开第一个会话
        if (conversations.value.length > 0 && !activeConversationId.value) {
          openConversation(conversations.value[0])
        }
      } catch (error) {
        console.error('获取会话列表失败:', error)
        if (error.response && error.response.status === 401) {
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          router.push('/login')
        } else {
          ElMessage.error('获取消息列表失败，请稍后重试')
        }
      } finally {
        loading.value = false
      }
    }
    
    // 获取另一个用户信息
    const getOtherUser = (conversation) => {
      const currentId = getCurrentUserId()
      // 检查conversation对象是否有buyer和seller字段
      if (conversation.buyer && conversation.seller) {
        return conversation.buyer.id === currentId ? conversation.seller : conversation.buyer
      }
      // 兼容旧的initiator/recipient字段
      if (conversation.initiator && conversation.recipient) {
        return conversation.initiator.id === currentId ? conversation.recipient : conversation.initiator
      }
      return {}
    }
    
    // 获取最后一条消息内容
    const getLastMessageContent = (conversation) => {
      if (conversation.last_message) {
        return conversation.last_message.content.length > 20 
          ? conversation.last_message.content.substring(0, 20) + '...' 
          : conversation.last_message.content
      }
      return '暂无消息'
    }
    
    // 格式化时间
    const formatTime = (timeString) => {
      const date = new Date(timeString)
      const now = new Date()
      const diffInDays = Math.floor((now - date) / (1000 * 60 * 60 * 24))
      
      if (diffInDays === 0) {
        // 今天
        return date.toLocaleTimeString('zh-CN', {
          hour: '2-digit',
          minute: '2-digit'
        })
      } else if (diffInDays === 1) {
        // 昨天
        return '昨天 ' + date.toLocaleTimeString('zh-CN', {
          hour: '2-digit',
          minute: '2-digit'
        })
      } else if (diffInDays < 7) {
        // 一周内
        return diffInDays + '天前'
      } else {
        // 超过一周
        return date.toLocaleDateString('zh-CN')
      }
    }
    
    // 打开会话
    const openConversation = (conversation) => {
      activeConversationId.value = conversation.id
      activeConversation.value = conversation
      chatVisible.value = true
      
      // 刷新会话列表以更新未读状态
      fetchConversations()
    }
    
    // 关闭聊天
    const closeChat = () => {
      // 在消息中心页面不真正关闭，只是清除选中状态
      activeConversationId.value = null
      activeConversation.value = null
    }
    
    // 返回首页
    const goHome = () => {
      router.push('/')
    }
    
    // 检查是否登录
    const isLoggedIn = computed(() => {
      return !!localStorage.getItem('access_token')
    })
    
    // 组件挂载时获取数据
    onMounted(() => {
      fetchConversations()
    })
    
    return {
      conversations,
      loading,
      activeConversationId,
      activeConversation,
      chatVisible,
      currentUserId,
      getOtherUser,
      getLastMessageContent,
      formatTime,
      openConversation,
      closeChat,
      goHome,
      isLoggedIn
    }
  }
}
</script>

<style scoped>
.messages-view {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.messages-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
  padding: 20px;
}

.messages-header {
  margin-bottom: 20px;
}

.messages-header h1 {
  font-size: 28px;
  font-weight: 600;
  color: #333;
}

.messages-content {
  flex: 1;
  display: grid;
  grid-template-columns: 1fr 2fr;
  gap: 20px;
  height: calc(100vh - 120px);
}

.conversations-list {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
}

.empty-conversations {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 400px;
  gap: 20px;
}

.conversation-item {
  display: flex;
  align-items: center;
  padding: 15px;
  cursor: pointer;
  transition: background-color 0.2s;
  border-bottom: 1px solid #f0f0f0;
}

.conversation-item:hover {
  background-color: #f5f7fa;
}

.conversation-item.active {
  background-color: #e6f7ff;
  border-left: 4px solid #1890ff;
}

.conversation-avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  overflow: hidden;
  margin-right: 15px;
  flex-shrink: 0;
}

.conversation-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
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

.user-name {
  font-weight: 600;
  color: #333;
  font-size: 16px;
}

.message-time {
  font-size: 12px;
  color: #999;
}

.conversation-product {
  margin-bottom: 8px;
}

.conversation-message {
  display: flex;
  align-items: center;
}

.sender-prefix {
  color: #666;
  margin-right: 4px;
}

.message-content {
  font-size: 14px;
  color: #666;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  flex: 1;
}

.unread-badge {
  background-color: #f56c6c;
  color: white;
  font-size: 12px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 10px;
  min-width: 20px;
  text-align: center;
}

.chat-panel {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.empty-chat-panel {
  background: #fff;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

@media (max-width: 768px) {
  .messages-content {
    grid-template-columns: 1fr;
    height: auto;
  }
  
  .chat-panel {
    display: none;
  }
  
  .conversation-item {
    padding: 12px;
  }
  
  .conversation-avatar {
    width: 40px;
    height: 40px;
  }
}
</style>