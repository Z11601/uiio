<template>
  <div class="not-found-view">
    <div class="not-found-container">
      <el-empty description="页面不存在或已被删除"></el-empty>
      <div class="error-code">404</div>
      <h2 class="error-title">抱歉，您访问的页面不存在</h2>
      <p class="error-message">
        您可能输入了错误的地址，或者该页面已被移除。
      </p>
      <el-button type="primary" @click="goHome">返回首页</el-button>
    </div>
  </div>
</template>

<script>
import { useRouter } from 'vue-router'

export default {
  name: 'NotFoundView',
  setup() {
    const router = useRouter()
    
    const goHome = () => {
      router.push('/')
    }
    
    return {
      goHome
    }
  }
}
</script>

<style scoped>
.not-found-view {
  min-height: calc(100vh - 200px);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 40px 20px;
}

.not-found-container {
  text-align: center;
  max-width: 500px;
  width: 100%;
  padding: 40px 20px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.error-code {
  font-size: 72px;
  font-weight: 700;
  color: #f56c6c;
  margin: 20px 0;
}

.error-title {
  font-size: 24px;
  color: #303133;
  margin-bottom: 16px;
  font-weight: 500;
}

.error-message {
  color: #606266;
  font-size: 16px;
  margin-bottom: 30px;
  line-height: 1.6;
}

.el-button {
  padding: 12px 32px;
  font-size: 16px;
}

@media (max-width: 768px) {
  .not-found-container {
    padding: 30px 15px;
  }
  
  .error-code {
    font-size: 56px;
    margin: 15px 0;
  }
  
  .error-title {
    font-size: 20px;
    margin-bottom: 12px;
  }
  
  .error-message {
    font-size: 14px;
    margin-bottom: 24px;
  }
}
</style>