<template>
  <div class="auth-page">
    <div class="auth-container">
      <el-card class="auth-card">
        <template #header>
          <div class="auth-header">
            <h2>重置密码</h2>
            <p>请输入您的新密码</p>
          </div>
        </template>
        
        <div v-if="!validToken" class="loading-message">
          <el-result
            icon="info"
            title="验证中..."
            sub-title="正在验证重置链接的有效性"
          />
        </div>
        
        <div v-else-if="tokenError" class="error-message">
          <el-result
            icon="error"
            title="链接无效或已过期"
            sub-title="重置链接已过期或无效，请重新申请"
          >
            <template #extra>
              <el-button type="primary" @click="$router.push('/forgot-password')">
                重新申请
              </el-button>
            </template>
          </el-result>
        </div>
        
        <div v-else-if="success" class="success-message">
          <el-result
            icon="success"
            title="密码重置成功"
            sub-title="您的密码已重置，请使用新密码登录"
          >
            <template #extra>
              <el-button type="primary" @click="$router.push('/login')">
                前往登录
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
          <el-alert
            title="请设置新密码"
            :description="`正在为邮箱 ${email} 重置密码`"
            type="info"
            :closable="false"
            style="margin-bottom: 20px"
          />
          
          <el-form-item label="新密码" prop="newPassword">
            <el-input
              v-model="form.newPassword"
              type="password"
              placeholder="请输入新密码（至少6位）"
              :prefix-icon="Lock"
              size="large"
              show-password
            />
          </el-form-item>
          
          <el-form-item label="确认新密码" prop="confirmPassword">
            <el-input
              v-model="form.confirmPassword"
              type="password"
              placeholder="请再次输入新密码"
              :prefix-icon="Lock"
              size="large"
              show-password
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
              重置密码
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Lock } from '@element-plus/icons-vue'
import request from '@/utils/request'

const route = useRoute()
const router = useRouter()

const formRef = ref(null)
const loading = ref(false)
const validToken = ref(false)
const tokenError = ref(false)
const success = ref(false)
const email = ref('')
const token = ref('')

const form = reactive({
  newPassword: '',
  confirmPassword: ''
})

const validatePass2 = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请再次输入密码'))
  } else if (value !== form.newPassword) {
    callback(new Error('两次输入密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, validator: validatePass2, trigger: 'blur' }
  ]
}

// 验证令牌
const verifyToken = async () => {
  const urlToken = route.query.token
  
  if (!urlToken) {
    tokenError.value = true
    return
  }
  
  token.value = urlToken
  
  try {
    const res = await request.get('/api/auth/verify-reset-token', {
      params: { token: urlToken }
    })
    
    if (res.success) {
      validToken.value = true
      email.value = res.data.email
    } else {
      tokenError.value = true
    }
  } catch (error) {
    tokenError.value = true
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  
  loading.value = true
  
  try {
    const res = await request.post('/api/auth/reset-password', {
      token: token.value,
      new_password: form.newPassword
    })
    
    if (res.success) {
      success.value = true
      ElMessage.success('密码重置成功')
    }
  } catch (error) {
    // 错误已在拦截器中处理
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  verifyToken()
})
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

.loading-message,
.error-message,
.success-message {
  padding: 20px 0;
}
</style>
