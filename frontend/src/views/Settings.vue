<template>
  <div class="settings-page">
    <NavBar />
    
    <div class="main-content">
      <el-card class="settings-card">
        <template #header>
          <div class="card-header">
            <span>账户设置</span>
          </div>
        </template>
        
        <el-tabs v-model="activeTab">
          <el-tab-pane label="修改密码" name="password">
            <el-form
              ref="passwordFormRef"
              :model="passwordForm"
              :rules="passwordRules"
              label-width="120px"
              class="settings-form"
            >
              <el-form-item label="当前密码" prop="currentPassword">
                <el-input
                  v-model="passwordForm.currentPassword"
                  type="password"
                  placeholder="请输入当前密码"
                  show-password
                  style="max-width: 400px"
                />
              </el-form-item>
              
              <el-form-item label="新密码" prop="newPassword">
                <el-input
                  v-model="passwordForm.newPassword"
                  type="password"
                  placeholder="请输入新密码（至少6位）"
                  show-password
                  style="max-width: 400px"
                />
              </el-form-item>
              
              <el-form-item label="确认新密码" prop="confirmPassword">
                <el-input
                  v-model="passwordForm.confirmPassword"
                  type="password"
                  placeholder="请再次输入新密码"
                  show-password
                  style="max-width: 400px"
                />
              </el-form-item>
              
              <el-form-item>
                <el-button
                  type="primary"
                  :loading="changingPassword"
                  @click="handleChangePassword"
                >
                  修改密码
                </el-button>
              </el-form-item>
            </el-form>
          </el-tab-pane>
          
          <el-tab-pane label="账户信息" name="info">
            <div class="account-info">
              <h4>账户基本信息</h4>
              
              <el-descriptions :column="1" border>
                <el-descriptions-item label="用户ID">
                  {{ userStore.user?.id }}
                </el-descriptions-item>
                <el-descriptions-item label="用户名">
                  {{ userStore.user?.username }}
                </el-descriptions-item>
                <el-descriptions-item label="注册时间">
                  {{ formatDate(userStore.user?.created_at) }}
                </el-descriptions-item>
                <el-descriptions-item label="最后登录">
                  {{ formatDate(userStore.user?.last_login) }}
                </el-descriptions-item>
                <el-descriptions-item label="邮箱验证状态">
                  <el-tag v-if="userStore.user?.is_verified" type="success">已验证</el-tag>
                  <el-tag v-else type="warning">未验证</el-tag>
                </el-descriptions-item>
              </el-descriptions>
              
              <el-divider />
              
              <h4>危险操作</h4>
              
              <div class="danger-zone">
                <div class="danger-item">
                  <div class="danger-info">
                    <span class="danger-title">退出登录</span>
                    <span class="danger-desc">退出当前账户，需要重新登录</span>
                  </div>
                  <el-button type="danger" plain @click="handleLogout">
                    退出登录
                  </el-button>
                </div>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import NavBar from '@/components/NavBar.vue'

const router = useRouter()
const userStore = useUserStore()

const activeTab = ref('password')
const passwordFormRef = ref(null)
const changingPassword = ref(false)

const passwordForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请再次输入密码'))
  } else if (value !== passwordForm.newPassword) {
    callback(new Error('两次输入密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  currentPassword: [
    { required: true, message: '请输入当前密码', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const formatDate = (dateString) => {
  if (!dateString) return '从未登录'
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

const handleChangePassword = async () => {
  const valid = await passwordFormRef.value?.validate().catch(() => false)
  if (!valid) return

  changingPassword.value = true

  try {
    const res = await userStore.changePassword({
      current_password: passwordForm.currentPassword,
      new_password: passwordForm.newPassword
    })

    if (res.success) {
      ElMessage.success('密码修改成功，请使用新密码重新登录')
      // 清除表单
      passwordForm.currentPassword = ''
      passwordForm.newPassword = ''
      passwordForm.confirmPassword = ''
      passwordFormRef.value?.resetFields()
      
      // 退出登录
      setTimeout(() => {
        userStore.logout()
        router.push('/login')
      }, 1500)
    }
  } finally {
    changingPassword.value = false
  }
}

const handleLogout = () => {
  ElMessageBox.confirm(
    '确定要退出登录吗？',
    '提示',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(() => {
    userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  }).catch(() => {})
}
</script>

<style scoped>
.settings-page {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.main-content {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.settings-card {
  min-height: 500px;
}

.card-header {
  font-size: 16px;
  font-weight: 600;
}

.settings-form {
  padding: 20px 0;
}

.account-info {
  padding: 20px 0;
}

.account-info h4 {
  margin-bottom: 20px;
  color: #303133;
}

.danger-zone {
  background-color: #fef0f0;
  border: 1px solid #fde2e2;
  border-radius: 4px;
  padding: 20px;
}

.danger-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.danger-info {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.danger-title {
  font-weight: 600;
  color: #f56c6c;
}

.danger-desc {
  font-size: 13px;
  color: #909399;
}

@media (max-width: 768px) {
  .main-content {
    padding: 10px;
  }
  
  .settings-form :deep(.el-form-item__label) {
    float: none;
    display: block;
    text-align: left;
    margin-bottom: 5px;
  }
}
</style>
