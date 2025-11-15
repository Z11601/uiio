<template>
  <el-dialog
    v-model="visible"
    :title="activeTab === 'login' ? '用户登录' : '用户注册'"
    width="400px"
    :close-on-click-modal="false"
  >
    <!-- 标签页切换 -->
    <el-tabs v-model="activeTab" @tab-click="handleTabClick">
      <el-tab-pane label="登录" name="login">
        <!-- 登录表单 -->
        <el-form :model="loginForm" :rules="loginRules" ref="loginFormRef" label-width="80px">
          <el-form-item label="学号" prop="student_id">
            <el-input
              v-model="loginForm.student_id"
              placeholder="请输入学号"
              prefix-icon="DocumentCopy"
            ></el-input>
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              prefix-icon="Lock"
              show-password
            ></el-input>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleLogin" :loading="isLoading">登录</el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>
      <el-tab-pane label="注册" name="register">
        <!-- 注册表单 -->
        <el-form :model="registerForm" :rules="registerRules" ref="registerFormRef" label-width="80px">
          <el-form-item label="学号" prop="student_id">
            <el-input
              v-model="registerForm.student_id"
              placeholder="请输入贵州中医药大学学号"
              prefix-icon="DocumentCopy"
            ></el-input>
          </el-form-item>
          <el-form-item label="用户名" prop="username">
            <el-input
              v-model="registerForm.username"
              placeholder="请设置用户名"
              prefix-icon="User"
            ></el-input>
          </el-form-item>
          <el-form-item label="姓名" prop="real_name">
            <el-input
              v-model="registerForm.real_name"
              placeholder="请输入真实姓名"
              prefix-icon="Avatar"
            ></el-input>
          </el-form-item>
          <el-form-item label="手机号" prop="phone_number">
            <el-input
              v-model="registerForm.phone_number"
              placeholder="请输入手机号"
              prefix-icon="Phone"
            ></el-input>
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="registerForm.password"
              type="password"
              placeholder="请设置密码（8位以上）"
              prefix-icon="Lock"
              show-password
            ></el-input>
          </el-form-item>
          <el-form-item label="确认密码" prop="password_confirm">
            <el-input
              v-model="registerForm.password_confirm"
              type="password"
              placeholder="请再次输入密码"
              prefix-icon="Lock"
              show-password
            ></el-input>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleRegister" :loading="isLoading">注册</el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>
    </el-tabs>
  </el-dialog>
</template>

<script>
import { ref, reactive, watch } from 'vue'
import axios from 'axios'

export default {
  name: 'LoginDialog',
  props: {
    visible: {
      type: Boolean,
      default: false
    }
  },
  emits: ['close', 'login-success'],
  setup(props, { emit }) {
    const activeTab = ref('login')
    const isLoading = ref(false)
    const loginFormRef = ref(null)
    const registerFormRef = ref(null)
    
    // 登录表单
    const loginForm = reactive({
      student_id: '',
      password: ''
    })
    
    // 注册表单
    const registerForm = reactive({
      student_id: '',
      username: '',
      real_name: '',
      phone_number: '',
      password: '',
      password_confirm: ''
    })
    
    // 登录表单验证规则
    const loginRules = {
      student_id: [
        { required: true, message: '请输入学号', trigger: 'blur' },
        { min: 10, max: 10, message: '学号必须为10位', trigger: 'blur' },
        { pattern: /^\d+$/, message: '学号只能包含数字', trigger: 'blur' }
      ],
      password: [
        { required: true, message: '请输入密码', trigger: 'blur' }
      ]
    }
    
    // 注册表单验证规则
    const registerRules = {
      student_id: [
        { required: true, message: '请输入学号', trigger: 'blur' },
        { min: 10, max: 10, message: '学号必须为10位', trigger: 'blur' },
        { pattern: /^\d+$/, message: '学号只能包含数字', trigger: 'blur' }
      ],
      username: [
        { required: true, message: '请输入用户名', trigger: 'blur' },
        { min: 3, max: 20, message: '用户名长度在3-20个字符', trigger: 'blur' }
      ],
      real_name: [
        { required: true, message: '请输入真实姓名', trigger: 'blur' },
        { min: 2, max: 10, message: '姓名长度在2-10个字符', trigger: 'blur' }
      ],
      phone_number: [
        { required: true, message: '请输入手机号', trigger: 'blur' },
        { len: 11, message: '手机号必须为11位', trigger: 'blur' },
        { pattern: /^1[3-9]\d{9}$/, message: '请输入有效的手机号', trigger: 'blur' }
      ],
      password: [
        { required: true, message: '请输入密码', trigger: 'blur' },
        { min: 8, message: '密码长度至少为8位', trigger: 'blur' }
      ],
      password_confirm: [
        { required: true, message: '请确认密码', trigger: 'blur' },
        {
          validator: (rule, value, callback) => {
            if (value !== registerForm.password) {
              callback(new Error('两次输入的密码不一致'))
            } else {
              callback()
            }
          },
          trigger: 'blur'
        }
      ]
    }
    
    // 处理标签页切换
    const handleTabClick = () => {
      // 切换标签时清空表单
      if (activeTab.value === 'login' && loginFormRef.value) {
        loginFormRef.value.resetFields()
      } else if (activeTab.value === 'register' && registerFormRef.value) {
        registerFormRef.value.resetFields()
      }
    }
    
    // 处理登录
    const handleLogin = async () => {
      if (!loginFormRef.value) return
      
      try {
        await loginFormRef.value.validate()
        isLoading.value = true
        
        const response = await axios.post('/api/auth/login/', loginForm)
        
        // 保存token
        localStorage.setItem('access_token', response.data.access)
        localStorage.setItem('refresh_token', response.data.refresh)
        
        // 发送登录成功事件
        emit('login-success', response.data.user)
        
        // 清空表单
        loginFormRef.value.resetFields()
      } catch (error) {
        if (error.response) {
          // 服务器返回错误
          if (error.response.data.detail) {
            ElMessage.error(error.response.data.detail)
          } else {
            ElMessage.error('登录失败，请检查学号和密码')
          }
        } else {
          ElMessage.error('网络错误，请稍后重试')
        }
      } finally {
        isLoading.value = false
      }
    }
    
    // 处理注册
    const handleRegister = async () => {
      if (!registerFormRef.value) return
      
      try {
        await registerFormRef.value.validate()
        isLoading.value = true
        
        await axios.post('/api/auth/register/', registerForm)
        
        ElMessage.success('注册成功，请登录')
        activeTab.value = 'login'
        registerFormRef.value.resetFields()
      } catch (error) {
        if (error.response) {
          // 服务器返回错误
          if (error.response.data) {
            // 显示具体的错误信息
            const errorMessages = []
            for (const [field, messages] of Object.entries(error.response.data)) {
              errorMessages.push(...messages)
            }
            ElMessage.error(errorMessages.join('\n'))
          } else {
            ElMessage.error('注册失败，请稍后重试')
          }
        } else {
          ElMessage.error('网络错误，请稍后重试')
        }
      } finally {
        isLoading.value = false
      }
    }
    
    // 监听对话框关闭
    watch(() => props.visible, (newVal) => {
      if (!newVal) {
        // 对话框关闭时清空表单
        activeTab.value = 'login'
        if (loginFormRef.value) {
          loginFormRef.value.resetFields()
        }
        if (registerFormRef.value) {
          registerFormRef.value.resetFields()
        }
      }
    })
    
    return {
      activeTab,
      isLoading,
      loginForm,
      loginFormRef,
      registerForm,
      registerFormRef,
      loginRules,
      registerRules,
      handleTabClick,
      handleLogin,
      handleRegister
    }
  }
}
</script>

<script setup>
// 导入ElMessage
import { ElMessage } from 'element-plus'
</script>