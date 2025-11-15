<template>
  <div class="my-products-view">
    <div class="my-products-container">
      <div class="page-header">
        <h2>我的商品</h2>
        <el-button type="primary" @click="goToPublish">发布商品</el-button>
      </div>
      
      <!-- 状态标签页 -->
      <div class="status-tabs">
        <el-radio-group v-model="statusFilter" size="large" @change="handleStatusChange">
          <el-radio-button label="">全部</el-radio-button>
          <el-radio-button label="available">在售中</el-radio-button>
          <el-radio-button label="sold">已售出</el-radio-button>
          <el-radio-button label="off_shelf">已下架</el-radio-button>
        </el-radio-group>
      </div>
      
      <!-- 搜索 -->
      <div class="search-bar">
        <el-input
          v-model="searchQuery"
          placeholder="搜索我的商品"
          prefix-icon="Search"
          class="search-input"
          clearable
          @clear="handleSearch"
        >
          <template #append>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
          </template>
        </el-input>
      </div>
      
      <!-- 商品列表 -->
      <el-table
        v-loading="isLoading"
        :data="filteredProducts"
        style="width: 100%"
        @selection-change="handleSelectionChange"
        border
      >
        <el-table-column type="selection" width="55" />
        
        <el-table-column prop="id" label="商品ID" width="80" />
        
        <el-table-column prop="title" label="商品标题" min-width="200">
          <template #default="scope">
            <div class="product-title" @click="goToDetail(scope.row.id)">
              {{ scope.row.title }}
            </div>
          </template>
        </el-table-column>
        
        <el-table-column prop="price" label="价格" width="100">
          <template #default="scope">
            <span class="price">¥{{ scope.row.price }}</span>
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
        
        <el-table-column prop="created_at" label="发布时间" width="180">
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
        
        <el-table-column prop="updated_at" label="更新时间" width="180">
          <template #default="scope">
            {{ formatDate(scope.row.updated_at) }}
          </template>
        </el-table-column>
        
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="scope">
            <el-button
              type="primary"
              size="small"
              @click="goToDetail(scope.row.id)"
              :disabled="isLoading"
            >
              查看
            </el-button>
            
            <!-- 只有在售和已下架的商品可以编辑 -->
            <el-button
              v-if="scope.row.status !== 'sold'"
              type="success"
              size="small"
              @click="handleEdit(scope.row.id)"
              :disabled="isLoading"
            >
              编辑
            </el-button>
            
            <!-- 只有在售和已下架的商品可以上架/下架 -->
            <el-button
              v-if="scope.row.status !== 'sold'"
              type="warning"
              size="small"
              @click="toggleStatus(scope.row)"
              :disabled="isLoading"
            >
              {{ scope.row.status === 'available' ? '下架' : '上架' }}
            </el-button>
            
            <!-- 所有状态的商品都可以删除 -->
            <el-button
              type="danger"
              size="small"
              @click="handleDelete(scope.row.id)"
              :disabled="isLoading"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="totalProducts"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
      
      <!-- 批量操作 -->
      <div v-if="selectedProducts.length > 0" class="batch-actions">
        <el-button type="danger" @click="batchDelete" :disabled="isLoading">
          批量删除 ({{ selectedProducts.length }})
        </el-button>
        <el-button type="warning" @click="batchToggleStatus" :disabled="isLoading">
          批量{{ selectedProducts[0]?.status === 'available' ? '下架' : '上架' }}
        </el-button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

export default {
  name: 'MyProductsView',
  setup() {
    const router = useRouter()
    
    // 跳转到发布商品页面
    const goToPublish = () => {
      router.push('/publish')
    }
    const products = ref([])
    const selectedProducts = ref([])
    const isLoading = ref(false)
    const searchQuery = ref('')
    const statusFilter = ref('')
    
    // 分页相关
    const currentPage = ref(1)
    const pageSize = ref(10)
    const totalProducts = ref(0)
    
    // 获取我的商品
    const fetchMyProducts = async () => {
      try {
        isLoading.value = true
        
        const response = await axios.get('/api/products/my_products/', {
          params: {
            page: currentPage.value,
            page_size: pageSize.value,
            search: searchQuery.value,
            status: statusFilter.value
          }
        })
        
        products.value = response.data.results
        totalProducts.value = response.data.count
      } catch (error) {
        console.error('获取我的商品失败:', error)
        ElMessage.error('获取商品失败，请稍后重试')
      } finally {
        isLoading.value = false
      }
    }
    
    // 过滤后的商品列表（客户端过滤）
    const filteredProducts = computed(() => {
      let result = [...products.value]
      
      // 搜索过滤
      if (searchQuery.value) {
        const query = searchQuery.value.toLowerCase()
        result = result.filter(product => 
          product.title.toLowerCase().includes(query) ||
          product.description.toLowerCase().includes(query)
        )
      }
      
      // 状态过滤
      if (statusFilter.value) {
        result = result.filter(product => product.status === statusFilter.value)
      }
      
      return result
    })
    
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
    
    // 处理选择变化
    const handleSelectionChange = (selection) => {
      selectedProducts.value = selection
    }
    
    // 跳转到商品详情
    const goToDetail = (productId) => {
      router.push(`/product/${productId}`)
    }
    
    // 编辑商品
    const handleEdit = (productId) => {
      router.push(`/product/edit/${productId}`)
    }
    
    // 切换商品状态
    const toggleStatus = async (product) => {
      try {
        const newStatus = product.status === 'available' ? 'off_shelf' : 'available'
        const newStatusText = newStatus === 'available' ? '上架' : '下架'
        
        await axios.patch(`/api/products/${product.id}/change_status/`, {
          status: newStatus
        })
        
        ElMessage.success(`商品${newStatusText}成功`)
        product.status = newStatus
      } catch (error) {
        console.error('状态更改失败:', error)
        ElMessage.error('状态更改失败，请稍后重试')
      }
    }
    
    // 删除商品
    const handleDelete = async (productId) => {
      try {
        await ElMessageBox.confirm('确定要删除此商品吗？删除后不可恢复！', '确认删除', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        
        await axios.delete(`/api/products/${productId}/`)
        ElMessage.success('商品删除成功')
        
        // 重新获取商品列表
        fetchMyProducts()
      } catch (error) {
        if (error.message !== 'cancel') {
          console.error('删除商品失败:', error)
          ElMessage.error('删除失败，请稍后重试')
        }
      }
    }
    
    // 批量删除
    const batchDelete = async () => {
      try {
        await ElMessageBox.confirm(`确定要删除选中的 ${selectedProducts.value.length} 个商品吗？删除后不可恢复！`, '确认批量删除', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        
        isLoading.value = true
        const idsToDelete = selectedProducts.value.map(p => p.id)
        
        // 依次删除商品（也可以实现批量删除API）
        for (const id of idsToDelete) {
          await axios.delete(`/api/products/${id}/`)
        }
        
        ElMessage.success(`成功删除 ${idsToDelete.length} 个商品`)
        selectedProducts.value = []
        
        // 重新获取商品列表
        fetchMyProducts()
      } catch (error) {
        if (error.message !== 'cancel') {
          console.error('批量删除失败:', error)
          ElMessage.error('批量删除失败，请稍后重试')
        }
      } finally {
        isLoading.value = false
      }
    }
    
    // 批量切换状态
    const batchToggleStatus = async () => {
      try {
        if (selectedProducts.value.length === 0) return
        
        const newStatus = selectedProducts.value[0].status === 'available' ? 'off_shelf' : 'available'
        const newStatusText = newStatus === 'available' ? '上架' : '下架'
        
        await ElMessageBox.confirm(`确定要${newStatusText}选中的 ${selectedProducts.value.length} 个商品吗？`, `确认批量${newStatusText}`, {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        
        isLoading.value = true
        const idsToUpdate = selectedProducts.value.map(p => p.id)
        
        // 依次更新状态
        for (const id of idsToUpdate) {
          await axios.patch(`/api/products/${id}/change_status/`, {
            status: newStatus
          })
        }
        
        ElMessage.success(`成功${newStatusText} ${idsToUpdate.length} 个商品`)
        
        // 重新获取商品列表
        fetchMyProducts()
      } catch (error) {
        if (error.message !== 'cancel') {
          console.error('批量状态更新失败:', error)
          ElMessage.error('批量操作失败，请稍后重试')
        }
      } finally {
        isLoading.value = false
      }
    }
    
    // 分页大小改变
    const handleSizeChange = (size) => {
      pageSize.value = size
      currentPage.value = 1
      fetchMyProducts()
    }
    
    // 当前页改变
    const handleCurrentChange = (current) => {
      currentPage.value = current
      fetchMyProducts()
    }
    
    // 处理状态标签切换
    const handleStatusChange = () => {
      currentPage.value = 1
      fetchMyProducts()
    }
    
    // 处理搜索
    const handleSearch = () => {
      currentPage.value = 1
      fetchMyProducts()
    }
    
    // 监听搜索变化
    const setupWatchers = () => {
      watch(searchQuery, (newQuery, oldQuery) => {
        // 避免初始值触发搜索
        if (newQuery !== oldQuery) {
          currentPage.value = 1
          fetchMyProducts()
        }
      })
    }
    
    onMounted(() => {
      fetchMyProducts()
      setupWatchers()
    })
    
    return {
        products,
        selectedProducts,
        isLoading,
        searchQuery,
        statusFilter,
        currentPage,
        pageSize,
        totalProducts,
        filteredProducts,
        getStatusTagType,
        getStatusText,
        formatDate,
        handleSelectionChange,
        goToDetail,
        handleEdit,
        toggleStatus,
        handleDelete,
        batchDelete,
        batchToggleStatus,
        handleSizeChange,
        handleCurrentChange,
        goToPublish,
        handleStatusChange,
        handleSearch
      }
  }
}
</script>

<script setup>
// 导入Element Plus组件
import { ElMessage, ElMessageBox } from 'element-plus'
import { watch } from 'vue'
</script>

<style scoped>
.my-products-view {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.my-products-container {
  background: #fff;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 15px;
  border-bottom: 1px solid #ebeef5;
}

.page-header h2 {
  font-size: 24px;
  font-weight: 600;
  color: #333;
  margin: 0;
}

.status-tabs {
  margin-bottom: 20px;
}

.search-bar {
  margin-bottom: 24px;
}

.search-input {
  width: 100%;
  max-width: 600px;
}

.product-title {
  color: #409eff;
  cursor: pointer;
  text-decoration: underline;
}

.price {
  font-weight: 600;
  color: #ff6700;
}

.pagination-container {
  margin-top: 24px;
  text-align: right;
}

.batch-actions {
  margin-top: 20px;
  display: flex;
  gap: 10px;
}

@media (max-width: 768px) {
  .my-products-container {
    padding: 20px;
  }
  
  .my-products-container h2 {
    font-size: 20px;
    margin-bottom: 20px;
  }
  
  .filter-bar {
    flex-direction: column;
  }
  
  .search-input,
  .status-select {
    width: 100%;
  }
  
  .el-table {
    font-size: 12px;
  }
  
  .pagination-container {
    text-align: center;
    margin-top: 20px;
  }
}
</style>