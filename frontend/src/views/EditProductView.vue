<template>
  <div class="edit-product-view">
    <div class="edit-product-container">
      <h2>编辑商品</h2>
      
      <el-form
        v-if="!isLoading && formData"
        :model="formData"
        :rules="rules"
        ref="formRef"
        label-width="100px"
      >
        <!-- 商品标题 -->
        <el-form-item label="商品标题" prop="title">
          <el-input
            v-model="formData.title"
            placeholder="请输入商品标题"
            maxlength="100"
            show-word-limit
          ></el-input>
        </el-form-item>
        
        <!-- 商品分类 -->
        <el-form-item label="商品分类" prop="category">
          <el-select v-model="formData.category" placeholder="请选择商品分类">
            <el-option
              v-for="category in categories"
              :key="category.id"
              :label="category.name"
              :value="category.id"
            ></el-option>
          </el-select>
        </el-form-item>
        
        <!-- 商品价格 -->
        <el-form-item label="商品价格" prop="price">
          <el-input-number
            v-model="formData.price"
            :min="0.01"
            :step="0.01"
            :precision="2"
            placeholder="请输入价格"
          ></el-input-number>
        </el-form-item>
        
        <!-- 联系方式 -->
        <el-form-item label="联系电话" prop="contact_phone">
          <el-input
            v-model="formData.contact_phone"
            placeholder="请输入手机号"
            maxlength="11"
          ></el-input>
        </el-form-item>
        
        <!-- 联系方式描述 -->
        <el-form-item label="备注信息" prop="contact_description">
          <el-input
            v-model="formData.contact_description"
            placeholder="可以添加额外的联系方式或备注"
            maxlength="200"
            show-word-limit
          ></el-input>
        </el-form-item>
        
        <!-- 商品描述 -->
        <el-form-item label="商品描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="6"
            placeholder="请详细描述商品信息"
            maxlength="1000"
            show-word-limit
          ></el-input>
        </el-form-item>
        
        <!-- 商品图片上传 -->
        <el-form-item label="商品图片">
          <el-upload
            v-model:file-list="imageList"
            action=""
            :multiple="true"
            :on-change="handleImageChange"
            :on-remove="handleImageRemove"
            :before-upload="beforeUploadImage"
            list-type="picture-card"
            :limit="9"
            :on-exceed="handleExceed"
          >
            <el-icon><Plus /></el-icon>
            <template #tip>
              <div class="el-upload__tip">
                请上传商品图片（最多9张）
              </div>
            </template>
          </el-upload>
        </el-form-item>
        
        <!-- 商品状态 -->
        <el-form-item label="商品状态" prop="status">
          <el-radio-group v-model="formData.status">
            <el-radio label="available">在售</el-radio>
            <el-radio label="off_shelf">已下架</el-radio>
            <el-radio label="sold" disabled>已售出</el-radio>
          </el-radio-group>
        </el-form-item>
        
        <!-- 操作按钮 -->
        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="isSubmitting">保存修改</el-button>
          <el-button @click="handleCancel">取消</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 加载状态 -->
      <div v-else class="loading-container">
        <el-empty description="加载中..."></el-empty>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import axios from 'axios'
import { Plus } from '@element-plus/icons-vue'

export default {
  name: 'EditProductView',
  setup() {
    const router = useRouter()
    const route = useRoute()
    const formRef = ref(null)
    const categories = ref([])
    const imageList = ref([])
    const isLoading = ref(true)
    const isSubmitting = ref(false)
    const productId = ref(route.params.id)
    
    // 表单数据
    const formData = reactive({
      title: '',
      category: '',
      price: '',
      description: '',
      contact_phone: '',
      contact_description: '',
      status: 'available'
    })
    
    // 表单验证规则
    const rules = {
      title: [
        { required: true, message: '请输入商品标题', trigger: 'blur' },
        { min: 2, max: 100, message: '标题长度在2-100个字符', trigger: 'blur' }
      ],
      category: [
        { required: true, message: '请选择商品分类', trigger: 'change' }
      ],
      price: [
        { required: true, message: '请输入商品价格', trigger: 'blur' },
        { type: 'number', min: 0.01, message: '价格必须大于0', trigger: 'blur' }
      ],
      description: [
        { required: true, message: '请输入商品描述', trigger: 'blur' },
        { min: 10, max: 1000, message: '描述长度在10-1000个字符', trigger: 'blur' }
      ],
      contact_phone: [
        { required: true, message: '请输入联系电话', trigger: 'blur' },
        { len: 11, message: '手机号必须为11位', trigger: 'blur' },
        { pattern: /^1[3-9]\d{9}$/, message: '请输入有效的手机号', trigger: 'blur' }
      ]
    }
    
    // 获取分类列表
    const fetchCategories = async () => {
      try {
        const response = await axios.get('/api/categories/')
        categories.value = response.data
      } catch (error) {
        console.error('获取分类失败:', error)
        ElMessage.error('获取分类失败，请稍后重试')
      }
    }
    
    // 获取商品详情
    const fetchProductDetail = async () => {
      try {
        const response = await axios.get(`/api/products/${productId.value}/`)
        const product = response.data
        
        // 填充表单数据
        formData.title = product.title
        formData.category = product.category
        formData.price = product.price
        formData.description = product.description
        formData.contact_phone = product.contact_phone
        formData.contact_description = product.contact_description || ''
        formData.status = product.status
        
        // 初始化图片列表
        if (product.images && product.images.length > 0) {
          product.images.forEach(image => {
            imageList.value.push({
              url: image.image,
              name: image.image.split('/').pop(),
              response: { status: 'success' },
              uid: image.id,
              isLocalImage: false
            })
          })
        }
      } catch (error) {
        console.error('获取商品详情失败:', error)
        ElMessage.error('获取商品详情失败')
        router.push('/my-products')
      } finally {
        isLoading.value = false
      }
    }
    
    // 处理图片改变
    const handleImageChange = (file, fileList) => {
      // 标记新上传的图片
      if (file.raw) {
        file.isLocalImage = true
      }
      imageList.value = fileList
    }
    
    // 处理图片移除
    const handleImageRemove = (file, fileList) => {
      imageList.value = fileList
    }
    
    // 上传前验证图片
    const beforeUploadImage = (file) => {
      // 验证文件类型
      const isImage = file.type.startsWith('image/')
      if (!isImage) {
        ElMessage.error('请上传图片文件')
        return false
      }
      
      // 验证文件大小（5MB以内）
      const isLt5M = file.size / 1024 / 1024 < 5
      if (!isLt5M) {
        ElMessage.error('图片大小不能超过5MB')
        return false
      }
      
      return true
    }
    
    // 处理超出限制
    const handleExceed = () => {
      ElMessage.warning('最多只能上传9张图片')
    }
    
    // 提交表单
    const handleSubmit = async () => {
      if (!formRef.value) return
      
      try {
        await formRef.value.validate()
        
        // 验证是否上传了图片
        if (imageList.value.length === 0) {
          ElMessage.warning('请至少上传一张商品图片')
          return
        }
        
        isSubmitting.value = true
        
        // 准备FormData
        const formDataToSubmit = new FormData()
        formDataToSubmit.append('title', formData.title)
        formDataToSubmit.append('category', formData.category)
        formDataToSubmit.append('price', formData.price)
        formDataToSubmit.append('description', formData.description)
        formDataToSubmit.append('contact_phone', formData.contact_phone)
        if (formData.contact_description) {
          formDataToSubmit.append('contact_description', formData.contact_description)
        }
        formDataToSubmit.append('status', formData.status)
        
        // 添加新上传的图片
        imageList.value.forEach(file => {
          if (file.isLocalImage) {
            formDataToSubmit.append('images', file.raw)
          }
        })
        
        // 发送更新请求
        const response = await axios.put(`/api/products/${productId.value}/`, formDataToSubmit, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })
        
        ElMessage.success('商品更新成功')
        
        // 跳转到商品详情页
        router.push(`/product/${response.data.id}`)
      } catch (error) {
        console.error('更新商品失败:', error)
        if (error.response) {
          // 显示具体的错误信息
          const errorMessages = []
          for (const [field, messages] of Object.entries(error.response.data)) {
            errorMessages.push(...messages)
          }
          ElMessage.error(errorMessages.length > 0 ? errorMessages.join('\n') : '更新失败，请稍后重试')
        } else {
          ElMessage.error('网络错误，请稍后重试')
        }
      } finally {
        isSubmitting.value = false
      }
    }
    
    // 取消编辑
    const handleCancel = () => {
      router.push(`/product/${productId.value}`)
    }
    
    // 组件挂载时获取数据
    onMounted(async () => {
      await Promise.all([
        fetchCategories(),
        fetchProductDetail()
      ])
    })
    
    return {
      formRef,
      formData,
      rules,
      categories,
      imageList,
      isLoading,
      isSubmitting,
      handleImageChange,
      handleImageRemove,
      beforeUploadImage,
      handleExceed,
      handleSubmit,
      handleCancel
    }
  }
}
</script>

<script setup>
// 导入Element Plus组件
import { ElMessage } from 'element-plus'
</script>

<style scoped>
.edit-product-view {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.edit-product-container {
  background: #fff;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.edit-product-container h2 {
  font-size: 24px;
  font-weight: 600;
  color: #333;
  margin: 0 0 30px 0;
  padding-bottom: 15px;
  border-bottom: 1px solid #ebeef5;
}

.loading-container {
  text-align: center;
  padding: 60px 0;
}

.el-form-item {
  margin-bottom: 24px;
}

.el-upload--picture-card {
  width: 120px;
  height: 120px;
}

@media (max-width: 768px) {
  .edit-product-container {
    padding: 20px;
  }
  
  .edit-product-container h2 {
    font-size: 20px;
    margin-bottom: 20px;
  }
  
  .el-form-item {
    margin-bottom: 20px;
  }
  
  .el-upload--picture-card {
    width: 100px;
    height: 100px;
  }
}
</style>