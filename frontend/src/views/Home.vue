<template>
  <div class="home-container">
    <NavBar />
    
    <div class="main-content">
      <el-row :gutter="20">
        <el-col :span="8" :xs="24">
          <el-card class="profile-card">
            <div class="avatar-section">
              <el-avatar
                :size="100"
                :src="avatarUrl"
                :icon="UserFilled"
                class="user-avatar"
              />
              <h3 class="username">{{ userStore.nickname }}</h3>
              <p class="user-id">@{{ userStore.username }}</p>
            </div>
            
            <el-divider />
            
            <div class="info-section">
              <div class="info-item">
                <el-icon><Message /></el-icon>
                <span>{{ userStore.email || '未设置邮箱' }}</span>
              </div>
              <div class="info-item">
                <el-icon><Phone /></el-icon>
                <span>{{ userStore.user?.phone || '未设置电话' }}</span>
              </div>
              <div class="info-item">
                <el-icon><Timer /></el-icon>
                <span>注册于 {{ formatDate(userStore.user?.created_at) }}</span>
              </div>
            </div>
            
            <el-divider />
            
            <div class="action-section">
              <el-button type="primary" @click="$router.push('/profile')">
                编辑资料
              </el-button>
              <el-button @click="$router.push('/settings')">
                账户设置
              </el-button>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="16" :xs="24">
          <el-card class="welcome-card">
            <template #header>
              <div class="card-header">
                <span>欢迎回来</span>
              </div>
            </template>
            
            <div class="welcome-content">
              <h2>你好，{{ userStore.nickname }}！</h2>
              <p>这是您的个人主页。您可以通过左侧菜单或上方导航栏管理您的账户信息。</p>
              
              <el-divider />
              
              <div class="quick-actions">
                <h4>快速操作</h4>
                <el-row :gutter="10">
                  <el-col :span="8" :xs="24">
                    <el-card shadow="hover" class="quick-card" @click="$router.push('/profile')">
                      <el-icon size="32" color="#409EFF"><User /></el-icon>
                      <p>修改资料</p>
                    </el-card>
                  </el-col>
                  <el-col :span="8" :xs="24">
                    <el-card shadow="hover" class="quick-card" @click="$router.push('/settings')">
                      <el-icon size="32" color="#67C23A"><Lock /></el-icon>
                      <p>修改密码</p>
                    </el-card>
                  </el-col>
                  <el-col :span="8" :xs="24">
                    <el-card shadow="hover" class="quick-card" @click="handleLogout">
                      <el-icon size="32" color="#F56C6C"><SwitchButton /></el-icon>
                      <p>退出登录</p>
                    </el-card>
                  </el-col>
                </el-row>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import { UserFilled, Message, Phone, Timer, User, Lock, SwitchButton } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import NavBar from '@/components/NavBar.vue'

const router = useRouter()
const userStore = useUserStore()

const avatarUrl = computed(() => {
  if (userStore.avatar) {
    return `/api/user/avatar/${userStore.avatar}`
  }
  return ''
})

const formatDate = (dateString) => {
  if (!dateString) return '未知'
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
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
.home-container {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.main-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.profile-card {
  margin-bottom: 20px;
}

.avatar-section {
  text-align: center;
  padding: 20px 0;
}

.user-avatar {
  margin-bottom: 16px;
}

.username {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.user-id {
  font-size: 14px;
  color: #909399;
}

.info-section {
  padding: 10px 0;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 0;
  color: #606266;
  font-size: 14px;
}

.info-item .el-icon {
  color: #909399;
  font-size: 16px;
}

.action-section {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.action-section .el-button {
  width: 100%;
}

.welcome-card {
  min-height: 400px;
}

.card-header {
  font-size: 16px;
  font-weight: 600;
}

.welcome-content h2 {
  color: #303133;
  margin-bottom: 10px;
}

.welcome-content p {
  color: #606266;
  line-height: 1.6;
}

.quick-actions {
  margin-top: 20px;
}

.quick-actions h4 {
  margin-bottom: 15px;
  color: #303133;
}

.quick-card {
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  margin-bottom: 10px;
}

.quick-card:hover {
  transform: translateY(-5px);
}

.quick-card p {
  margin-top: 10px;
  color: #606266;
  font-size: 14px;
}

@media (max-width: 768px) {
  .main-content {
    padding: 10px;
  }
  
  .el-col {
    margin-bottom: 15px;
  }
}
</style>
