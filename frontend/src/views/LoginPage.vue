<template>
  <div class="login-page">
    <div class="login-container">
      <div class="login-form">
        <h2>贵州中医药大学二手交易平台</h2>
        <h3>用户登录</h3>
        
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
                <el-button type="primary" @click="handleLogin" :loading="isLoading" class="login-btn">登录</el-button>
              </el-form-item>
              <div class="test-account">
                <p>测试账号：</p>
                <p>学号: student 或 2021100001</p>
                <p>密码: zcmu123456</p>
              </div>
            </el-form>
          </el-tab-pane>
          <el-tab-pane label="注册" name="register">
            <!-- 注册表单 -->
            <el-form :model="registerForm" :rules="registerRules" ref="registerFormRef" label-width="80px">
              <el-form-item label="学号" prop="student_id">
                <el-input
                  v-model="registerForm.student_id"
                  placeholder="请输入学号"
                  prefix-icon="DocumentCopy"
                ></el-input>
              </el-form-item>
              <el-form-item label="用户名" prop="username">
                <el-input
                  v-model="registerForm.username"
                  placeholder="请输入用户名"
                  prefix-icon="User"
                ></el-input>
              </el-form-item>
              <el-form-item label="真实姓名" prop="real_name">
                <el-input
                  v-model="registerForm.real_name"
                  placeholder="请输入真实姓名"
                  prefix-icon="UserFilled"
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
                  placeholder="请输入密码"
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
        
        <div class="back-to-home">
          <router-link to="/" class="back-link">返回首页</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { ElMessage } from 'element-plus'

export default {
  name: 'LoginPage',
  setup() {
    const router = useRouter()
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
        { required: true, message: '请输入密码', trigger: 'blur' },
        { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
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
        { min: 2, max: 20, message: '用户名长度在2到20个字符之间', trigger: 'blur' }
      ],
      real_name: [
        { required: true, message: '请输入真实姓名', trigger: 'blur' }
      ],
      phone_number: [
        { required: true, message: '请输入手机号', trigger: 'blur' },
        { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
      ],
      password: [
        { required: true, message: '请输入密码', trigger: 'blur' },
        { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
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
        
        // 模拟登录（在实际环境中替换为真实API调用）
        if ((loginForm.student_id === 'student' || loginForm.student_id === '2021100001') && loginForm.password === 'zcmu123456') {
          // 模拟保存token
          localStorage.setItem('access_token', 'mock_access_token')
          localStorage.setItem('refresh_token', 'mock_refresh_token')
          
          // 模拟用户数据
          const userData = {
            student_id: loginForm.student_id,
            username: '测试用户',
            real_name: '测试学生',
            phone_number: '13800138000'
          }
          
          ElMessage.success('登录成功')
          
          // 获取重定向参数，如果存在则跳转到该页面，否则跳转到首页
          const redirectPath = router.currentRoute.value.query.redirect || '/'
          router.push(redirectPath)
        } else {
          ElMessage.error('登录失败，请检查学号和密码')
        }
      } catch (error) {
        if (error.name === 'ValidationError') {
          // 表单验证错误，不需要额外处理
        } else if (error.response) {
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
        
        // 在实际环境中替换为真实API调用
        // const response = await axios.post('/api/auth/register/', registerForm)
        
        // 模拟注册成功
        ElMessage.success('注册成功，请登录')
        
        // 切换到登录标签
        activeTab.value = 'login'
        
        // 清空注册表单
        registerFormRef.value.resetFields()
      } catch (error) {
        if (error.name === 'ValidationError') {
          // 表单验证错误，不需要额外处理
        } else if (error.response) {
          // 服务器返回错误
          if (error.response.data.student_id) {
            ElMessage.error(error.response.data.student_id[0])
          } else if (error.response.data.username) {
            ElMessage.error(error.response.data.username[0])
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

<style scoped>
.login-page {
  min-height: 100vh;
  background-color: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.login-container {
  width: 100%;
  max-width: 450px;
}

.login-form {
  background-color: white;
  padding: 40px;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.login-form h2 {
  text-align: center;
  color: #409EFF;
  margin-bottom: 10px;
  font-size: 24px;
}

.login-form h3 {
  text-align: center;
  color: #606266;
  margin-bottom: 30px;
  font-size: 18px;
  font-weight: normal;
}

.login-btn {
  width: 100%;
}

.test-account {
  margin-top: 20px;
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 4px;
  font-size: 14px;
  color: #606266;
}

.test-account p {
  margin: 5px 0;
}

.back-to-home {
  margin-top: 20px;
  text-align: center;
}

.back-link {
  color: #409EFF;
  text-decoration: none;
  font-size: 14px;
}

.back-link:hover {
  text-decoration: underline;
}

@media (max-width: 768px) {
  .login-form {
    padding: 30px 20px;
  }
}
</style>