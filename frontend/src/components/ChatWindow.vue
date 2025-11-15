<template>
  <!-- 添加额外的调试div -->
  <div style="position: fixed; top: 10px; right: 10px; background: yellow; padding: 10px; z-index: 9999;">
    <div>ChatWindow可见性: {{ visible }}</div>
    <div>会话ID: {{ conversationId }}</div>
    <div>组件状态: {{ minimized ? '最小化' : '正常' }}</div>
  </div>
  
  <div class="chat-window" v-if="visible && !minimized">
    <div class="debug-info">聊天窗口可见: {{ visible }}</div>
    <div class="chat-header">
      <div class="header-info">
        <img 
          :src="otherUserAvatar || '/media/placeholder.png'" 
          alt="用户头像" 
          class="user-avatar"
        />
        <div class="header-text">
          <div class="user-name">{{ otherUserName }}</div>
          <div class="product-title">{{ productTitle }}</div>
        </div>
      </div>
      <div class="header-actions">
        <el-icon @click="minimizeChat" class="minimize-icon"><Minus /></el-icon>
        <el-icon @click="closeChat" class="close-icon"><Close /></el-icon>
      </div>
    </div>
    
    <div class="chat-messages" ref="messageContainer" v-if="!loading">
      <div v-if="messages.length === 0" class="empty-messages">
        <p>暂无消息，开始对话吧~</p>
      </div>
      <div 
        v-for="message in messages" 
        :key="message.id" 
        :class="['message-item', message.sender.id === currentUserId ? 'sent' : 'received']"
      >
        <div class="message-bubble">
          <div class="message-content">{{ message.content }}</div>
          <div class="message-time">{{ formatTime(message.created_at) }}</div>
        </div>
      </div>
    </div>
    
    <div v-else class="loading-messages">
      <el-skeleton :rows="5" animated />
    </div>
    
    <div class="chat-input">
      <el-input
        v-model="inputMessage"
        type="textarea"
        :rows="2"
        placeholder="输入消息..."
        :maxlength="500"
        show-word-limit
        @keyup.enter.ctrl="sendMessage"
      ></el-input>
      <div class="input-actions">
        <el-button 
          type="primary" 
          @click="sendMessage"
          :disabled="!inputMessage.trim() || sending"
        >
          {{ sending ? '发送中...' : '发送' }}
        </el-button>
      </div>
    </div>
  </div>
  
  <!-- 最小化状态的聊天窗口 -->
  <div v-else-if="minimized" class="chat-window-minimized" @click="restoreChat">
    <div class="minimized-info">
      <span class="user-name">{{ otherUserName }}</span>
      <span class="product-title">{{ productTitle }}</span>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { Minus, Close } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

export default {
  name: 'ChatWindow',
  components: {
    Minus,
    Close
  },
  props: {
    visible: {
      type: Boolean,
      default: false
    },
    conversationId: {
      type: String,
      default: null
    },
    otherUser: {
      type: Object,
      default: () => ({})
    },
    product: {
      type: Object,
      default: () => ({})
    }
  },
  emits: ['close', 'minimize', 'restore', 'update:visible'],
  setup(props, { emit }) {
    const router = useRouter()
    const messages = ref([])
    const inputMessage = ref('')
    const loading = ref(false)
    const sending = ref(false)
    const minimized = ref(false)
    const messageContainer = ref(null)
    const currentUserId = ref(localStorage.getItem('user_id') || null)
    
    const otherUserName = ref('未知用户')
    const otherUserAvatar = ref(null)
    const productTitle = ref('未知商品')
    
    // 格式化时间
    const formatTime = (time) => {
      if (!time) return ''
      const date = new Date(time)
      return new Intl.DateTimeFormat('zh-CN', {
        hour: '2-digit',
        minute: '2-digit'
      }).format(date)
    }
    
    // 滚动到底部
    const scrollToBottom = () => {
      nextTick(() => {
        if (messageContainer.value) {
          messageContainer.value.scrollTop = messageContainer.value.scrollHeight
        }
      })
    }
    
    // 获取消息列表
    const fetchMessages = async () => {
      if (!props.conversationId) return
      
      // 如果是测试会话ID，直接使用模拟数据
      if (props.conversationId && props.conversationId.startsWith('test-')) {
        console.log('使用测试模拟消息数据')
        messages.value = [
          {
            id: 'test-msg-1',
            content: '这是一条测试消息，欢迎使用校园二手交易平台聊天功能！',
            created_at: new Date().toISOString(),
            sender: {
              id: 'test-sender',
              username: '测试用户'
            }
          }
        ]
        loading.value = false
        scrollToBottom()
        return
      }
      
      loading.value = true
      try {
        // 添加认证头
        const config = {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('access_token')}`
          }
        }
        const response = await axios.get(`/api/conversations/${props.conversationId}/messages/`, config)
        messages.value = response.data
        scrollToBottom()
      } catch (error) {
        console.error('获取消息失败:', error)
        if (error.response && error.response.status === 401) {
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          router.push('/login')
        } else {
          ElMessage.error('获取消息失败，请稍后重试')
        }
      } finally {
        loading.value = false
      }
    }
    
    // 发送消息
    const sendMessage = async () => {
      if (!inputMessage.value.trim() || sending.value || !props.conversationId) return
      
      const content = inputMessage.value.trim()
      inputMessage.value = ''
      sending.value = true
      
      // 如果是测试会话ID，模拟发送消息
      if (props.conversationId && props.conversationId.startsWith('test-')) {
        console.log('模拟发送消息:', content)
        const mockMessage = {
          id: `test-msg-${Date.now()}`,
          content: content,
          created_at: new Date().toISOString(),
          sender: {
            id: currentUserId.value,
            username: '当前用户'
          }
        }
        messages.value.push(mockMessage)
        scrollToBottom()
        sending.value = false
        ElMessage.success('测试消息已发送')
        return
      }
      
      try {
        const config = {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
            'Content-Type': 'application/json'
          }
        }
        // 准备消息数据，包含recipient字段
        const messageData = {
          conversation_id: props.conversationId,
          content: content
        }
        
        // 如果有otherUser信息，添加recipient
        if (props.otherUser && props.otherUser.id) {
          messageData.recipient = props.otherUser.id
        }
        
        const response = await axios.post('/api/messages/', messageData, config)
        
        messages.value.push(response.data)
        scrollToBottom()
      } catch (error) {
        console.error('发送消息失败:', error)
        inputMessage.value = content // 恢复输入
        if (error.response && error.response.status === 401) {
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          router.push('/login')
        } else {
          ElMessage.error('发送消息失败，请稍后重试')
        }
      } finally {
        sending.value = false
      }
    }
    
    // 关闭聊天窗口
    const closeChat = () => {
      emit('close')
      emit('update:visible', false)
    }
    
    // 最小化聊天窗口
    const minimizeChat = () => {
      minimized.value = true
      emit('minimize')
      emit('update:visible', false)
    }
    
    // 恢复聊天窗口
    const restoreChat = () => {
      minimized.value = false
      emit('restore')
      emit('update:visible', true)
      fetchMessages() // 恢复时重新获取消息
    }
    
    // 监听props变化
    watch(() => props.otherUser, (newUser) => {
      console.log('ChatWindow - otherUser变化:', newUser)
      if (newUser) {
        otherUserName.value = newUser.username || '未知用户'
        otherUserAvatar.value = newUser.avatar || null
      }
    }, { immediate: true })
    
    watch(() => props.product, (newProduct) => {
      console.log('ChatWindow - product变化:', newProduct)
      if (newProduct) {
        productTitle.value = newProduct.title || '未知商品'
      }
    }, { immediate: true })
    
    watch(() => props.conversationId, (newId) => {
      console.log('ChatWindow - conversationId变化:', newId)
      if (newId && props.visible) {
        fetchMessages()
      }
    })
    
    watch(() => props.visible, (newVisible) => {
      console.log('ChatWindow - visible变化:', newVisible)
      if (newVisible && props.conversationId) {
        fetchMessages()
      }
    })
    
    // 添加定期刷新消息（模拟实时更新）
    let refreshInterval = null
    
    onMounted(() => {
      // 设置定时器定期刷新消息
      refreshInterval = setInterval(() => {
        if (props.visible && props.conversationId) {
          fetchMessages()
        }
      }, 5000) // 每5秒刷新一次
      
      // 清理函数
      return () => {
        if (refreshInterval) {
          clearInterval(refreshInterval)
        }
      }
    })
    
    return {
      messages,
      inputMessage,
      loading,
      sending,
      minimized,
      messageContainer,
      currentUserId,
      otherUserName,
      otherUserAvatar,
      productTitle,
      formatTime,
      sendMessage,
      closeChat,
      minimizeChat,
      restoreChat
    }
  }
}
</script>

<style scoped>
.debug-info {
  background: #fff3cd;
  color: #856404;
  padding: 5px 10px;
  border-bottom: 1px solid #ffeaa7;
  font-size: 12px;
  font-weight: bold;
}

.chat-window {
  position: fixed;
  bottom: 20px;
  right: 20px;
  width: 400px;
  height: 500px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  display: flex;
  flex-direction: column;
  z-index: 1000;
  transition: all 0.3s ease;
}

.chat-window-minimized {
  position: fixed;
  bottom: 20px;
  right: 20px;
  width: 300px;
  height: 60px;
  background: #409EFF;
  border-radius: 30px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  padding: 0 20px;
  cursor: pointer;
  z-index: 1000;
  transition: all 0.3s ease;
}

.chat-window-minimized:hover {
  background: #66b1ff;
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
}

.minimized-info {
  display: flex;
  flex-direction: column;
}

.minimized-info .user-name {
  color: #fff;
  font-weight: 500;
  font-size: 14px;
}

.minimized-info .product-title {
  color: rgba(255, 255, 255, 0.8);
  font-size: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  background: #f5f7fa;
  border-bottom: 1px solid #e4e7ed;
  border-radius: 12px 12px 0 0;
}

.header-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
}

.header-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.user-name {
  font-weight: 500;
  color: #303133;
}

.product-title {
  font-size: 12px;
  color: #909399;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 200px;
}

.header-actions {
  display: flex;
  gap: 5px;
}

.minimize-icon, .close-icon {
  cursor: pointer;
  color: #909399;
  transition: color 0.3s;
}

.minimize-icon:hover, .close-icon:hover {
  color: #606266;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 15px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.empty-messages {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  color: #909399;
}

.message-item {
  display: flex;
  margin-bottom: 10px;
}

.message-item.sent {
  justify-content: flex-end;
}

.message-item.received {
  justify-content: flex-start;
}

.message-bubble {
  max-width: 70%;
  padding: 10px 15px;
  border-radius: 8px;
  word-wrap: break-word;
}

.message-item.sent .message-bubble {
  background: #409EFF;
  color: #fff;
}

.message-item.received .message-bubble {
  background: #f5f7fa;
  color: #303133;
}

.message-content {
  font-size: 14px;
  line-height: 1.5;
}

.message-time {
  font-size: 12px;
  opacity: 0.7;
  margin-top: 5px;
  text-align: right;
}

.loading-messages {
  flex: 1;
  padding: 15px;
}

.chat-input {
  padding: 15px;
  border-top: 1px solid #e4e7ed;
  background: #fafafa;
}

.input-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 10px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .chat-window {
    width: 90%;
    height: 80vh;
    bottom: 10px;
    right: 5%;
    left: 5%;
  }
  
  .chat-window-minimized {
    width: 80%;
    right: 10%;
    left: 10%;
  }
  
  .message-bubble {
    max-width: 85%;
  }
}
</style>