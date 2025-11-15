<template>
  <div class="publish-view">
    <div class="publish-container">
      <h2>发布二手商品</h2>
      <el-form :model="formData" :rules="rules" ref="formRef" label-width="100px">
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
        
        <!-- 新旧程度 -->
          <el-form-item label="新旧程度" prop="condition">
            <el-radio-group v-model="formData.condition">
              <el-radio :label="'brand_new'">全新</el-radio>
              <el-radio :label="'like_new'">几乎全新</el-radio>
              <el-radio :label="'good'">良好</el-radio>
              <el-radio :label="'fair'">一般</el-radio>
              <el-radio :label="'poor'">较差</el-radio>
            </el-radio-group>
          </el-form-item>
          
          <!-- 交易方式 -->
          <el-form-item label="交易方式" prop="trade_method">
            <el-checkbox-group v-model="formData.trade_method" @change="handleTradeMethodChange">
              <el-checkbox :label="'self_pickup'">线下自提</el-checkbox>
              <el-checkbox :label="'delivery'">送货上门</el-checkbox>
            </el-checkbox-group>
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
        
          <!-- 交易地点 -->
          <el-form-item 
            label="交易地点" 
            prop="trade_location" 
            v-if="formData.trade_method && (formData.trade_method.includes('self_pickup') || formData.trade_method.includes('delivery'))"
          >
            <el-input
              v-model="formData.trade_location"
              placeholder="请输入交易地点，如学校某个具体位置"
              maxlength="200"
              show-word-limit
            ></el-input>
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
            placeholder="请详细描述商品信息，如成色、购买时间、使用情况等"
            maxlength="1000"
            show-word-limit
          ></el-input>
        </el-form-item>
        
        <!-- 商品图片上传 -->
        <el-form-item label="商品图片" prop="images">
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
                请上传商品图片，最多9张，单张不超过5MB
              </div>
            </template>
          </el-upload>
        </el-form-item>
        
        <!-- 操作按钮 -->
        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="isSubmitting">发布商品</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { Plus } from '@element-plus/icons-vue'

export default {
  name: 'PublishView',
  setup() {
    const router = useRouter()
    const formRef = ref(null)
    const categories = ref([])
    const imageList = ref([])
    const isSubmitting = ref(false)
    
    // 表单数据
    const formData = reactive({
      title: '',
      category: '',
      price: 0,
      description: '',
      contact_phone: '',
      contact_description: '',
      condition: 'good', // 新旧程度，默认良好
      trade_method: [], // 交易方式
      trade_location: '' // 交易地点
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
      ],
      condition: [
        { required: true, message: '请选择新旧程度', trigger: 'change' }
      ],
      trade_method: [
        { required: true, message: '请至少选择一种交易方式', trigger: 'change' },
        { type: 'array', min: 1, message: '请至少选择一种交易方式', trigger: 'change' }
      ],
      trade_location: [
        {
          validator: (rule, value, callback) => {
            // 当选择了线下自提或送货上门时，交易地点必填
            if (formData.trade_method && 
                (formData.trade_method.includes('self_pickup') || 
                 formData.trade_method.includes('delivery')) && 
                !value) {
              callback(new Error('请输入交易地点'));
            } else {
              callback();
            }
          },
          trigger: 'blur'
        },
        { max: 200, message: '交易地点最多200个字符', trigger: 'blur' }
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
    
    // 处理图片改变
    const handleImageChange = (file, fileList) => {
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
    
    // 处理交易方式变化
    const handleTradeMethodChange = () => {
      // 监听交易方式变化，用于显示/隐藏交易地点
      // 触发表单验证
      if (formRef.value) {
        formRef.value.validateField('trade_location');
      }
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
        formDataToSubmit.append('condition', formData.condition)
        formDataToSubmit.append('trade_method', JSON.stringify(formData.trade_method))
        formDataToSubmit.append('trade_location', formData.trade_location)
        if (formData.contact_description) {
          formDataToSubmit.append('contact_description', formData.contact_description)
        }
        
        // 添加图片
        imageList.value.forEach(file => {
          formDataToSubmit.append('images', file.raw)
        })
        
        // 发送请求
        const response = await axios.post('/api/products/', formDataToSubmit, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })
        
        ElMessage.success('商品发布成功')
        
        // 跳转到商品详情页
        router.push(`/product/${response.data.id}`)
      } catch (error) {
        console.error('发布商品失败:', error)
        if (error.response) {
          // 显示具体的错误信息
          const errorMessages = []
          for (const [field, messages] of Object.entries(error.response.data)) {
            errorMessages.push(...messages)
          }
          ElMessage.error(errorMessages.length > 0 ? errorMessages.join('\n') : '发布失败，请稍后重试')
        } else {
          ElMessage.error('网络错误，请稍后重试')
        }
      } finally {
        isSubmitting.value = false
      }
    }
    
    // 重置表单
    const handleReset = () => {
      if (formRef.value) {
        formRef.value.resetFields()
      }
      imageList.value = []
      formData.condition = 'good'
      formData.trade_method = []
      formData.trade_location = ''
    }
    
    // 组件挂载时获取分类
    onMounted(() => {
      fetchCategories()
    })
    
    return {
      formRef,
      formData,
      rules,
      categories,
      imageList,
      isSubmitting,
      handleImageChange,
      handleImageRemove,
      beforeUploadImage,
      handleExceed,
      handleTradeMethodChange,
      handleSubmit,
      handleReset
    }
  }
}
</script>

<script setup>
// 导入Element Plus组件
import { ElMessage } from 'element-plus'
</script>

<style scoped>
.publish-view {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.publish-container {
  background: #fff;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.publish-container h2 {
  font-size: 24px;
  font-weight: 600;
  color: #333;
  margin: 0 0 30px 0;
  padding-bottom: 15px;
  border-bottom: 1px solid #ebeef5;
}

.el-form-item {
  margin-bottom: 24px;
}

.el-upload--picture-card {
  width: 120px;
  height: 120px;
}

@media (max-width: 768px) {
  .publish-container {
    padding: 20px;
  }
  
  .publish-container h2 {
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