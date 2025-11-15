<template>
  <div class="product-detail-view">
    <div v-if="loading" class="loading-container">
      <el-loading :fullscreen="true" text="加载中..." />
    </div>
    
    <div v-else-if="product" class="product-detail">
      <!-- 商品图片轮播 -->
      <div class="product-images">
        <el-carousel height="400px" v-if="product.images && product.images.length > 0">
          <el-carousel-item v-for="(image, index) in product.images" :key="index">
            <img :src="image.image" alt="商品图片" class="carousel-image" />
          </el-carousel-item>
        </el-carousel>
        <div v-else class="no-image">
          <el-empty description="暂无图片" />
        </div>
      </div>
      
      <!-- 商品基本信息 -->
      <div class="product-basic-info">
        <h1 class="product-title">{{ product.title }}</h1>
        <div class="product-price">￥{{ product.price }}</div>
        <div class="product-status" :class="getStatusClass(product.status)">
          {{ getStatusText(product.status) }}
        </div>
        
        <!-- 卖家信息 -->
        <div class="seller-info">
          <div class="info-item">
            <span class="label">卖家：</span>
            <span class="value">{{ product.seller && product.seller.student_id ? product.seller.student_id : '未知卖家' }}</span>
          </div>
          <div class="info-item">
            <span class="label">发布时间：</span>
            <span class="value">{{ formatTime(product.created_at) }}</span>
          </div>
          <div class="info-item">
            <span class="label">分类：</span>
            <span class="value">{{ product.category ? product.category.name : '未分类' }}</span>
          </div>
        </div>
        
        <!-- 联系方式 -->
        <div class="contact-info">
          <h3>联系方式</h3>
          <div class="contact-phone">
              <el-icon><Phone /></el-icon>
              <span>{{ product.contact_phone ? maskPhoneNumber(product.contact_phone) : '未提供联系方式' }}</span>
            </div>
          <div v-if="product.contact_description" class="contact-desc">
            {{ product.contact_description }}
          </div>
        </div>
        
        <!-- 操作按钮 -->
        <div class="action-buttons">
          <div v-if="isOwner">
            <el-button type="primary" @click="goEdit">编辑商品</el-button>
            <el-button type="warning" @click="handleChangeStatus">
              {{ product.status === 0 ? '下架商品' : '上架商品' }}
            </el-button>
            <el-button type="danger" @click="handleDelete">删除商品</el-button>
          </div>
          <div v-else-if="product.status === 0 && isLoggedIn">
            <!-- 添加直接测试按钮，忽略API调用直接打开聊天窗口 -->
            <el-button type="primary" @click="openChatWindow">联系卖家</el-button>
            <el-button type="success" @click="testChatWindow">测试聊天窗口</el-button>
          </div>
          <div v-else-if="product.status === 0 && !isLoggedIn">
            <el-button type="primary" @click="goLogin">登录后联系卖家</el-button>
          </div>
        </div>
      </div>
      
      <!-- 聊天窗口 -->
      <ChatWindow
        v-if="chatWindowVisible && product"
        v-model:visible="chatWindowVisible"
        :conversation-id="currentConversation?.id"
        :other-user="sellerInfo"
        :product="product"
        @close="handleChatClose"
      />
      
      <!-- 商品详细描述 -->
      <div class="product-description">
        <h2>商品详情</h2>
        <div class="description-content">
          {{ product.description }}
        </div>
      </div>
    </div>
    
    <!-- 商品不存在 -->
    <div v-else-if="notFound" class="product-not-found">
      <el-empty description="商品不存在或已删除" />
      <el-button type="primary" @click="$router.push('/')">返回首页</el-button>
    </div>
    
    <!-- 其他错误 -->
    <div v-else class="product-not-found">
      <el-empty description="加载商品失败" />
      <el-button type="primary" @click="fetchProductDetail">重新加载</el-button>
      <el-button @click="$router.push('/')">返回首页</el-button>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import * as axios from 'axios'
import ChatWindow from '../components/ChatWindow.vue'

export default {
  name: 'ProductDetailView',
  components: {
    ChatWindow
  },
  setup() {
    const router = useRouter()
    const route = useRoute()
    const product = ref(null)
    const loading = ref(true)
    const chatWindowVisible = ref(false)
    const currentConversation = ref(null)
    const sellerInfo = ref({})
    const notFound = ref(false)
    
    // 计算是否是商品所有者
        const isOwner = computed(() => {
          const currentUser = JSON.parse(localStorage.getItem('userInfo'))
          return product.value && currentUser && 
                 product.value.seller && 
                 product.value.seller.student_id && 
                 product.value.seller.student_id === currentUser.student_id
        })
    
    // 获取商品详情
    const fetchProductDetail = async () => {
      const productId = route.params.id
      console.log('开始获取商品详情，ID:', productId)
      console.log('检查axios是否可用:', typeof axios.get === 'function')
      loading.value = true
      notFound.value = false
      
      try {
        const apiUrl = `/api/products/${productId}/`
        console.log('发送API请求到:', apiUrl)
        const response = await axios.get(apiUrl)
        console.log('收到商品详情响应状态:', response.status)
        console.log('响应数据结构:', Object.keys(response.data || {}))
        product.value = response.data
        console.log('商品详情加载完成')
        
        // 更新页面标题
        document.title = `${product.value.title} - 贵州中医药大学二手交易平台`
      } catch (error) {
        console.error('获取商品详情失败:', error.message)
        if (error.response) {
          console.error('服务器响应状态:', error.response.status)
          console.error('服务器响应数据:', error.response.data)
        }
        product.value = null
        if (error.response && error.response.status === 404) {
          notFound.value = true
        }
      } finally {
        loading.value = false
      }
    }
    
    // 获取当前用户是否已登录
    const isLoggedIn = computed(() => {
      return !!localStorage.getItem('access_token')
    })
    
    // 格式化时间
    const formatTime = (timeString) => {
      const date = new Date(timeString)
      return date.toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
    }
    
    // 手机号脱敏
    const maskPhoneNumber = (phone) => {
      if (!phone || phone.length !== 11) return phone
      return phone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
    }
    
    // 获取状态文本
    const getStatusText = (status) => {
      const statusMap = {
        0: '在售',
        1: '已售',
        2: '下架'
      }
      return statusMap[status] || '未知'
    }
    
    // 获取状态样式类
    const getStatusClass = (status) => {
      const classMap = {
        0: 'status-on-sale',
        1: 'status-sold-out',
        2: 'status-off-shelf'
      }
      return classMap[status] || ''
    }
    
    // 去登录页面
    const goLogin = () => {
      router.push('/login')
    }
    
    // 创建或获取会话并打开聊天窗口
    const openChatWindow = async () => {
      if (!product.value || !product.value.seller) return
      
      try {
        // 创建或获取会话
        console.log('开始创建会话，卖家ID:', product.value.seller.id, '商品ID:', product.value.id)
        console.log('用户登录状态:', isLoggedIn.value)
        console.log('用户信息:', JSON.parse(localStorage.getItem('userInfo')))
        
        // 确保设置请求头
        const config = {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
            'Content-Type': 'application/json'
          }
        }
        
        const response = await axios.post('/conversations/create_or_get/', {
          recipient_id: product.value.seller.id,
          product_id: product.value.id
        }, config)
        
        console.log('会话创建响应:', response.data)
        currentConversation.value = response.data
        
        // 获取卖家信息
        sellerInfo.value = product.value.seller
        console.log('卖家信息:', sellerInfo.value)
        
        // 打开聊天窗口
        chatWindowVisible.value = true
        console.log('聊天窗口可见状态设置为:', chatWindowVisible.value)
      } catch (error) {
        console.error('创建会话失败:', error)
        if (error.response && error.response.status === 401) {
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          router.push('/login')
        } else {
          ElMessage.error('无法创建聊天，请稍后重试')
          console.error('错误详情:', error.response ? error.response.data : error)
        }
      }
    }
    
    // 处理聊天窗口关闭
    const handleChatClose = () => {
      console.log('聊天窗口关闭')
      chatWindowVisible.value = false
    }
    
    // 直接测试聊天窗口功能（不调用API）
    const testChatWindow = () => {
      console.log('直接测试聊天窗口功能')
      
      // 模拟会话数据
      currentConversation.value = {
        id: 'test-conversation-1',
        buyer: JSON.parse(localStorage.getItem('userInfo')),
        seller: product.value.seller,
        product: product.value
      }
      
      // 设置卖家信息
      sellerInfo.value = product.value.seller
      
      // 直接打开聊天窗口
      chatWindowVisible.value = true
      console.log('测试聊天窗口已打开:', chatWindowVisible.value)
    }
    
    // 去编辑页面
    const goEdit = () => {
      router.push(`/edit-product/${route.params.id}`)
    }
    
    // 修改商品状态
    const handleChangeStatus = async () => {
      const newStatus = product.value.status === 0 ? 2 : 0
      
      try {
        await axios.post(`/products/${route.params.id}/change_status/`, {
          status: newStatus
        })
        
        ElMessage.success(newStatus === 0 ? '商品已上架' : '商品已下架')
        product.value.status = newStatus
      } catch (error) {
        console.error('修改商品状态失败:', error)
        ElMessage.error('操作失败，请稍后重试')
      }
    }
    
    // 删除商品
    const handleDelete = () => {
      ElMessageBox.confirm('确定要删除这个商品吗？', '删除确认', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          await axios.delete(`/products/${route.params.id}/`)
          ElMessage.success('商品已删除')
          router.push('/my-products')
        } catch (error) {
          console.error('删除商品失败:', error)
          ElMessage.error('删除失败，请稍后重试')
        }
      }).catch(() => {
        // 取消删除
      })
    }
    
    // 组件挂载时获取数据
    onMounted(() => {
      fetchProductDetail()
    })
    
    return {
      product,
      loading,
      notFound,
      isOwner,
      isLoggedIn,
      chatWindowVisible,
      currentConversation,
      sellerInfo,
      formatTime,
      maskPhoneNumber,
      getStatusText,
      getStatusClass,
      goEdit,
      handleChangeStatus,
      handleDelete,
      goLogin,
      openChatWindow,
      handleChatClose
    }
  }
}
</script>

<script setup>
// 导入Element Plus组件
import { ElMessage, ElMessageBox } from 'element-plus'
import { Phone } from '@element-plus/icons-vue'
</script>

<style scoped>
.product-detail-view {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.product-detail {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 30px;
  margin-bottom: 30px;
}

.product-images {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.carousel-image {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.no-image {
  height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f5f5;
}

.product-basic-info {
  background: #fff;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.product-title {
  font-size: 24px;
  font-weight: 600;
  color: #333;
  margin: 0 0 20px 0;
}

.product-price {
  font-size: 32px;
  font-weight: 700;
  color: #f56c6c;
  margin-bottom: 20px;
}

.product-status {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 14px;
  margin-bottom: 20px;
}

.status-on-sale {
  background: #ecf5ff;
  color: #409eff;
}

.status-sold-out {
  background: #f0f9eb;
  color: #67c23a;
}

.status-off-shelf {
  background: #f5f5f5;
  color: #909399;
}

.seller-info {
  margin-bottom: 30px;
}

.info-item {
  margin-bottom: 10px;
  font-size: 14px;
}

.info-item .label {
  color: #606266;
  margin-right: 10px;
}

.info-item .value {
  color: #303133;
}

.contact-info {
  background: #f5f7fa;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 30px;
}

.contact-info h3 {
  font-size: 16px;
  font-weight: 500;
  margin: 0 0 15px 0;
  color: #333;
}

.contact-phone {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  color: #f56c6c;
  margin-bottom: 10px;
}

.contact-desc {
  color: #606266;
  font-size: 14px;
}

.action-buttons {
  display: flex;
  gap: 10px;
}

.product-description {
  background: #fff;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.product-description h2 {
  font-size: 20px;
  font-weight: 600;
  color: #333;
  margin: 0 0 20px 0;
  padding-bottom: 10px;
  border-bottom: 1px solid #ebeef5;
}

.description-content {
  line-height: 1.8;
  color: #606266;
  font-size: 15px;
  white-space: pre-wrap;
}

.product-not-found {
  background: #fff;
  padding: 60px 0;
  border-radius: 8px;
  text-align: center;
}

.product-not-found .el-button {
  margin-top: 20px;
}

@media (max-width: 768px) {
  .product-detail {
    grid-template-columns: 1fr;
    gap: 20px;
  }
  
  .product-basic-info {
    padding: 20px;
  }
  
  .product-title {
    font-size: 20px;
  }
  
  .product-price {
    font-size: 28px;
  }
  
  .product-images {
    height: 300px;
  }
  
  .el-carousel {
    height: 300px !important;
  }
  
  .no-image {
    height: 300px;
  }
}
</style>