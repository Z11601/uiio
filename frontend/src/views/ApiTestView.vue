<template>
  <div class="api-test-view">
    <h1>API测试页面</h1>
    
    <div class="test-section">
      <h2>测试商品列表API</h2>
      <el-button @click="testProductList">测试商品列表</el-button>
      <div v-if="productListLoading" class="loading">加载中...</div>
      <div v-else-if="productListError" class="error">错误: {{ productListError }}</div>
      <div v-else-if="productList" class="result">
        <h3>结果:</h3>
        <pre>{{ JSON.stringify(productList, null, 2) }}</pre>
      </div>
    </div>
    
    <div class="test-section">
      <h2>测试商品详情API</h2>
      <el-input v-model="productId" placeholder="输入商品ID" style="width: 200px; margin-right: 10px;"></el-input>
      <el-button @click="testProductDetail">测试商品详情</el-button>
      <div v-if="productDetailLoading" class="loading">加载中...</div>
      <div v-else-if="productDetailError" class="error">错误: {{ productDetailError }}</div>
      <div v-else-if="productDetail" class="result">
        <h3>结果:</h3>
        <pre>{{ JSON.stringify(productDetail, null, 2) }}</pre>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import axios from 'axios'

export default {
  name: 'ApiTestView',
  setup() {
    const productList = ref(null)
    const productListLoading = ref(false)
    const productListError = ref(null)
    
    const productId = ref('1')
    const productDetail = ref(null)
    const productDetailLoading = ref(false)
    const productDetailError = ref(null)
    
    const testProductList = async () => {
      console.log('开始测试商品列表API...')
      productListLoading.value = true
      productListError.value = null
      
      try {
        console.log('发送请求到 /api/public/products/')
        const response = await axios.get('/api/public/products/')
        console.log('收到响应:', response.data)
        productList.value = response.data
      } catch (error) {
        console.error('测试商品列表失败:', error)
        productListError.value = error.message || '未知错误'
      } finally {
        productListLoading.value = false
      }
    }
    
    const testProductDetail = async () => {
      console.log('开始测试商品详情API...')
      productDetailLoading.value = true
      productDetailError.value = null
      
      try {
        const url = `/api/public/products/${productId.value}/`
        console.log('发送请求到', url)
        const response = await axios.get(url)
        console.log('收到响应:', response.data)
        productDetail.value = response.data
      } catch (error) {
        console.error('测试商品详情失败:', error)
        productDetailError.value = error.message || '未知错误'
      } finally {
        productDetailLoading.value = false
      }
    }
    
    return {
      productList,
      productListLoading,
      productListError,
      productId,
      productDetail,
      productDetailLoading,
      productDetailError,
      testProductList,
      testProductDetail
    }
  }
}
</script>

<style scoped>
.api-test-view {
  padding: 20px;
}

.test-section {
  margin-bottom: 40px;
  padding: 20px;
  background: #f5f5f5;
  border-radius: 8px;
}

.loading {
  margin-top: 20px;
  color: #409eff;
}

.error {
  margin-top: 20px;
  color: #f56c6c;
}

.result {
  margin-top: 20px;
  background: #fff;
  padding: 20px;
  border-radius: 4px;
  max-height: 500px;
  overflow-y: auto;
}

pre {
  white-space: pre-wrap;
  word-break: break-word;
}
</style>