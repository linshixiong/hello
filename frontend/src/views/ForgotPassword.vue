<template>
  <div class="auth-page">
    <div class="auth-container">
      <el-card class="auth-card">
        <template #header>
          <div class="auth-header">
            <h2>找回密码</h2>
            <p>输入您的邮箱，我们将发送重置链接</p>
          </div>
        </template>
        
        <div v-if="success" class="success-message">
          <el-result
            icon="success"
            title="邮件已发送"
            :sub-title="`密码重置链接已发送到 ${form.email}，请查收邮件`"
          >
            <template #extra>
              <el-button type="primary" @click="$router.push('/login')">
                返回登录
              </el-button>
            </template>
          </el-result>
        </div>
        
        <el-form
          v-else
          ref="formRef"
          :model="form"
          :rules="rules"
          label-position="top"
          @keyup.enter="handleSubmit"
        >
          <el-form-item label="邮箱地址" prop="email">
            <el-input
              v-model="form.email"
              placeholder="请输入注册时使用的邮箱"
              :prefix-icon="Message"
              size="large"
            />
          </el-form-item>
          
          <el-form-item>
            <el-button
              type="primary"
              size="large"
              :loading="loading"
              @click="handleSubmit"
              style="width: 100%"
            >
              发送重置链接
            </el-button>
          </el-form-item>
        </el-form>
        
        <div v-if="!success" class="auth-footer">
          <p>
            想起密码了？
            <el-link type="primary" @click="$router.push('/login')">
              返回登录
            </el-link>
          </p>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { Message } from '@element-plus/icons-vue'
import request from '@/utils/request'

const formRef = ref(null)
const loading = ref(false)
const success = ref(false)

const form = reactive({
  email: ''
})

const rules = {
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ]
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  
  loading.value = true
  
  try {
    const res = await request.post('/api/auth/forgot-password', {
      email: form.email
    })
    
    if (res.success) {
      success.value = true
      ElMessage.success('重置链接已发送')
    }
  } catch (error) {
    // 错误已在拦截器中处理
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.auth-container {
  width: 100%;
  max-width: 420px;
}

.auth-card {
  border-radius: 12px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.auth-header {
  text-align: center;
}

.auth-header h2 {
  margin: 0 0 8px 0;
  color: #303133;
  font-size: 24px;
}

.auth-header p {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.success-message {
  padding: 20px 0;
}

.auth-footer {
  text-align: center;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}

.auth-footer p {
  margin: 0;
  color: #606266;
  font-size: 14px;
}
</style>
