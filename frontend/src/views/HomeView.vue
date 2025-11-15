<template>
  <div class="home-view">
    <!-- 顶部操作栏 -->
    <div class="top-actions">
      <!-- 左侧商品类型切换 -->
      <div class="tab-section">
        <el-radio-group v-model="activeTab" size="large" @change="handleTabChange">
          <el-radio-button label="all">全部商品</el-radio-button>
          <el-radio-button label="my">我的商品</el-radio-button>
        </el-radio-group>
      </div>
      
      <!-- 右侧发布按钮 - 确保始终显示 -->
      <div class="publish-section">
        <template v-if="isLoggedIn">
          <el-button type="primary" size="large" icon="Plus" @click="goToPublish" class="main-publish-button">
            发布商品
          </el-button>
        </template>
        <template v-else>
          <el-button type="primary" size="large" icon="Plus" @click="goToLogin" class="main-publish-button">
            登录发布
          </el-button>
        </template>
      </div>
    </div>
    
    <!-- 浮动发布按钮 - 提供额外的访问方式 -->
    <div class="floating-publish-button">
      <template v-if="isLoggedIn">
        <el-button type="primary" circle size="large" icon="Plus" @click="goToPublish" class="float-button">
        </el-button>
      </template>
      <template v-else>
        <el-button type="primary" circle size="large" icon="Plus" @click="goToLogin" class="float-button">
        </el-button>
      </template>
    </div>
    
    <!-- 搜索和筛选区域 -->
    <div class="search-filter-section">
      <div class="search-bar">
        <el-input
          v-model="searchQuery"
          placeholder="搜索商品标题或描述"
          prefix-icon="Search"
          clearable
          @clear="handleSearch"
        >
          <template #append>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
          </template>
        </el-input>
      </div>
      <div class="filter-options">
        <el-select v-model="categoryId" placeholder="选择分类" clearable @change="handleSearch">
          <el-option
            v-for="category in categories"
            :key="category.id"
            :label="category.name"
            :value="category.id"
          ></el-option>
        </el-select>
        <el-select v-model="sortOrder" placeholder="价格排序" @change="handleSearch">
          <el-option label="默认排序" value="default"></el-option>
          <el-option label="价格从低到高" value="asc"></el-option>
          <el-option label="价格从高到低" value="desc"></el-option>
        </el-select>
        <el-select v-if="activeTab === 'my'" v-model="statusFilter" placeholder="状态筛选" clearable @change="handleSearch">
          <el-option label="全部状态" value=""></el-option>
          <el-option label="在售" value="available"></el-option>
          <el-option label="已售出" value="sold"></el-option>
          <el-option label="已下架" value="off_shelf"></el-option>
        </el-select>
      </div>
    </div>
    
    <!-- 商品列表 - 根据切换显示不同视图 -->
      <div class="product-list">
        <!-- 我的商品表格视图 -->
        <div v-if="activeTab === 'my'" class="my-products-table">
          <el-table
            v-loading="loading"
            :data="products"
            style="width: 100%"
            border
          >
            <el-table-column prop="id" label="商品ID" width="80" />
            <el-table-column prop="title" label="商品标题" min-width="200">
              <template #default="scope">
                <div class="table-product-title" @click="goToDetail(scope.row.id)">
                  {{ scope.row.title }}
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="price" label="价格" width="100">
              <template #default="scope">
                <span class="table-price">¥{{ scope.row.price }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="category" label="分类" width="120">
              <template #default="scope">
                {{ scope.row.category?.name || '-' }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag
                  :type="getStatusTagType(scope.row.status)"
                  :effect="'light'"
                >
                  {{ getStatusText(scope.row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="发布时间" width="160">
              <template #default="scope">
                {{ formatDate(scope.row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="220" fixed="right">
              <template #default="scope">
                <el-button
                  type="primary"
                  size="small"
                  @click="goToDetail(scope.row.id)"
                >
                  查看
                </el-button>
                <el-button
                  type="success"
                  size="small"
                  @click="handleEdit(scope.row.id)"
                  :disabled="scope.row.status === 'sold'"
                >
                  编辑
                </el-button>
                <el-button
                  type="warning"
                  size="small"
                  @click="toggleStatus(scope.row)"
                  :disabled="scope.row.status === 'sold'"
                >
                  {{ scope.row.status === 'available' ? '下架' : '上架' }}
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
        
        <!-- 全部商品网格视图 -->
        <div v-else class="product-grid">
          <div v-if="products.length === 0 && !loading" class="empty-state">
            <el-empty description="暂无商品数据" :image-size="120"></el-empty>
            <p style="text-align: center; margin-top: 20px; color: #909399;">
              数据库中还没有商品，请先添加商品
            </p>
          </div>
          <div v-for="product in products" :key="product.id" class="product-card">
            <router-link :to="`/product/${product.id}`" class="product-link" title="点击查看商品详情">
              <div class="product-image">
                <img :src="product.first_image || '/placeholder.png'" alt="商品图片" />
              </div>
              <div class="product-info">
                <h3 class="product-title">{{ product.title || '未命名商品' }}</h3>
                <div class="product-price">￥{{ product.price || '0' }}</div>
                <div class="product-meta">
                  <span class="product-seller">{{ product.seller || '未知卖家' }}</span>
                  <span class="product-time">{{ product.created_at ? formatTime(product.created_at) : '未知时间' }}</span>
                </div>
              </div>
            </router-link>
          </div>
        </div>
      
      <!-- 无商品提示 -->
      <div v-if="products.length === 0 && !loading" class="no-products">
        <el-empty :description="activeTab === 'my' ? '您还没有发布商品' : '暂无商品'" />
        <div v-if="activeTab === 'my'" class="publish-hint">
          <el-button type="primary" @click="goToPublish">去发布商品</el-button>
        </div>
      </div>
    </div>
    
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-container">
      <el-loading :fullscreen="true" text="加载中..." />
    </div>
  </div>
</template>

<script>
import { ref, onMounted, computed, getCurrentInstance } from 'vue'
import { useRouter } from 'vue-router'
import * as axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

export default {
  name: 'HomeView',
  setup() {
    const router = useRouter()
    const products = ref([])
    const categories = ref([])
    const searchQuery = ref('')
    const categoryId = ref('')
    const sortOrder = ref('default')
    const loading = ref(false)
    const activeTab = ref('all')
    const statusFilter = ref('')
    
    // 检查用户是否已登录
    const isLoggedIn = computed(() => {
      return !!localStorage.getItem('access_token')
    })
    
    // 获取分类列表
    const fetchCategories = async () => {
      try {
        const response = await axios.get('/api/categories/')
        categories.value = response.data
      } catch (error) {
        console.error('获取分类失败:', error)
      }
    }
    
    // 获取商品列表
    const fetchProducts = async () => {
      console.log('开始获取商品列表...')
      loading.value = true
      try {
        const params = {}
        
        // 添加搜索参数
        if (searchQuery.value.trim()) {
          params.search = searchQuery.value.trim()
          console.log('添加搜索参数:', params.search)
        }
        
        // 添加分类筛选
        if (categoryId.value) {
          params.category = categoryId.value
          console.log('添加分类筛选:', params.category)
        }
        
        // 添加排序
        if (sortOrder.value !== 'default') {
          params.sort_price = sortOrder.value
          console.log('添加排序参数:', params.sort_price)
        }
        
        // 根据当前标签获取不同的商品列表
        let response
        let apiEndpoint
        
        if (activeTab.value === 'my') {
          // 检查是否登录
          const token = localStorage.getItem('access_token')
          if (!token) {
            console.warn('用户未登录，切换到全部商品')
            ElMessage.warning('请先登录查看我的商品')
            activeTab.value = 'all'
            loading.value = false
            return
          }
          
          // 添加状态筛选
          if (statusFilter.value) {
            params.status = statusFilter.value
            console.log('添加状态筛选:', params.status)
          }
          
          // 获取我的商品
          apiEndpoint = '/api/products/my_products/'
          console.log('准备发送API请求到:', apiEndpoint)
          console.log('请求参数:', params)
          
          response = await axios.get(apiEndpoint, { params })
        } else {
          // 使用正确的API路径获取所有商品列表
          apiEndpoint = '/api/products/'
          console.log('准备发送API请求到:', apiEndpoint)
          console.log('请求参数:', params)
          
          response = await axios.get(apiEndpoint, { params })
        }
        
        console.log('收到API响应状态码:', response.status)
        console.log('响应数据结构:', Object.keys(response.data || {}))
        
        // 确保数据格式正确
        if (response && response.data) {
          products.value = Array.isArray(response.data) ? response.data : 
                         (response.data.results ? response.data.results : [])
          console.log(`获取商品列表成功，商品数量: ${products.value.length}`)
        } else {
          console.error('API响应格式错误，没有data字段')
          products.value = []
          ElMessage.warning('未获取到有效数据，请稍后重试')
        }
      } catch (error) {
        console.error('获取商品列表失败:', error)
        console.error('错误详情:', error.message)
        
        if (error.response) {
          console.error('服务器响应状态:', error.response.status)
          console.error('服务器响应数据:', error.response.data)
          ElMessage.error(`获取商品列表失败: 服务器返回错误 ${error.response.status}`)
        } else if (error.request) {
          console.error('网络请求失败:', error.request)
          ElMessage.error('网络连接失败，请检查您的网络')
        } else {
          ElMessage.error(`获取商品列表失败: ${error.message || '未知错误'}`)
        }
        
        products.value = []
      } finally {
        console.log('商品列表获取完成，加载状态设为false')
        loading.value = false
      }
    }
    
    // 处理搜索
    const handleSearch = () => {
      fetchProducts()
    }
    
    // 处理标签切换
    const handleTabChange = () => {
      fetchProducts()
    }
    
    // 跳转到商品详情
    const goToDetail = (productId) => {
      router.push(`/product/${productId}`)
    }
    
    // 跳转到编辑页面
    const handleEdit = (productId) => {
      router.push(`/edit-product/${productId}`)
    }
    
    // 跳转到发布页面
    const goToPublish = () => {
      router.push('/publish')
    }
    
    // 跳转到登录页面
    const goToLogin = () => {
      router.push('/login')
    }
    
    // 切换商品状态
    const toggleStatus = async (product) => {
      try {
        const newStatus = product.status === 'available' ? 'off_shelf' : 'available'
        const newStatusText = newStatus === 'available' ? '上架' : '下架'
        
        await axios.patch(`/products/${product.id}/change_status/`, {
          status: newStatus
        })
        
        ElMessage.success(`商品${newStatusText}成功`)
        product.status = newStatus
      } catch (error) {
        console.error('状态更改失败:', error)
        ElMessage.error('状态更改失败，请稍后重试')
      }
    }
    
    // 获取状态对应的标签类型
    const getStatusTagType = (status) => {
      switch (status) {
        case 'available': return 'success'
        case 'sold': return 'info'
        case 'off_shelf': return 'warning'
        default: return 'default'
      }
    }
    
    // 获取状态文本
    const getStatusText = (status) => {
      const statusMap = {
        available: '在售',
        sold: '已售出',
        off_shelf: '已下架'
      }
      return statusMap[status] || '未知'
    }
    
    // 格式化日期
    const formatDate = (dateString) => {
      if (!dateString) return ''
      const date = new Date(dateString)
      return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
    }
    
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
      } else if (diffDays < 30) {
        return `${diffDays}天前`
      } else {
        return date.toLocaleDateString('zh-CN')
      }
    }
    
    // 组件挂载时获取数据
    onMounted(() => {
      console.log('组件挂载，初始化数据...')
      console.log('检查axios是否可用:', typeof axios.get === 'function')
      fetchCategories()
      fetchProducts()
    })
    
    return {
      products,
      categories,
      searchQuery,
      categoryId,
      sortOrder,
      loading,
      activeTab,
      statusFilter,
      isLoggedIn,
      handleSearch,
      handleTabChange,
      goToDetail,
      handleEdit,
      goToPublish,
      goToLogin,
      toggleStatus,
      getStatusTagType,
      getStatusText,
      formatDate,
      formatTime
    }
  }
}
</script>

<style scoped>
.home-view {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.top-actions {
  margin-bottom: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  flex-wrap: wrap;
}

.tab-section {
  flex: 1;
}

.publish-section {
  margin-left: auto;
}

.main-publish-button {
  font-weight: 600;
  padding: 12px 24px;
  font-size: 16px;
  transition: all 0.3s ease;
}

.main-publish-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.3);
}

/* 浮动发布按钮 - 固定在右下角 */
.floating-publish-button {
  position: fixed;
  bottom: 30px;
  right: 30px;
  z-index: 1000;
}

.float-button {
  width: 56px;
  height: 56px;
  background-color: #409EFF;
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.4);
  transition: all 0.3s ease;
}

.float-button:hover {
  transform: translateY(-3px) scale(1.05);
  box-shadow: 0 6px 16px rgba(64, 158, 255, 0.5);
}

.publish-button {
  font-weight: 600;
  transition: all 0.3s ease;
}

.publish-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.3);
}

.search-filter-section {
  background: #fff;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.search-bar {
  margin-bottom: 15px;
}

.filter-options {
  display: flex;
  gap: 15px;
  flex-wrap: wrap;
}

.filter-options .el-select {
  width: 200px;
}

/* 我的商品表格样式 */
.my-products-table {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.table-product-title {
  color: #409eff;
  cursor: pointer;
  text-decoration: underline;
}

.table-price {
  font-weight: 600;
  color: #ff6700;
}

/* 发布商品提示 */
.publish-hint {
  text-align: center;
  margin-top: 20px;
}

.publish-hint .el-button {
  padding: 12px 24px;
  font-size: 16px;
}

/* 发布按钮样式 */
.publish-button {
  font-weight: 600;
  transition: all 0.3s ease;
}

.publish-button:hover {
  transform: translateY(-2px);
}

/* 商品类型标签样式 */
.product-type-tabs {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.product-list {
  min-height: 400px;
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.product-card {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.product-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.product-link {
  display: block;
  text-decoration: none;
  color: inherit;
}

.product-image {
  height: 200px;
  overflow: hidden;
  background: #f5f5f5;
}

.product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.product-card:hover .product-image img {
  transform: scale(1.05);
}

.product-info {
  padding: 15px;
}

.product-title {
  font-size: 16px;
  font-weight: 500;
  margin: 0 0 10px 0;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  height: 44px;
}

.product-price {
  font-size: 18px;
  font-weight: 600;
  color: #f56c6c;
  margin-bottom: 10px;
}

.product-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #909399;
}

.no-products {
  background: #fff;
  padding: 60px 0;
  border-radius: 8px;
  margin-top: 20px;
}

@media (max-width: 768px) {
  .product-grid {
    grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
    gap: 15px;
  }
  
  .product-image {
    height: 150px;
  }
  
  .search-filter-section {
    padding: 15px;
  }
  
  .filter-options .el-select {
    width: 100%;
    margin-bottom: 10px;
  }
  
  .product-type-tabs {
    margin-bottom: 15px;
  }
  
  /* 移动端表格适配 */
  .my-products-table .el-table {
    font-size: 12px;
  }
  
  .my-products-table .el-button {
    padding: 4px 8px;
    font-size: 12px;
    margin-right: 5px;
  }
}
</style>