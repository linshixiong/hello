<template>
  <div class="profile-page">
    <NavBar />
    
    <div class="main-content">
      <el-row :gutter="20">
        <el-col :span="8" :xs="24">
          <el-card class="avatar-card">
            <template #header>
              <span>头像设置</span>
            </template>
            
            <div class="avatar-section">
              <el-avatar
                :size="120"
                :src="avatarPreview || avatarUrl"
                :icon="UserFilled"
                class="profile-avatar"
              />
              
              <div class="avatar-actions">
                <el-upload
                  class="avatar-uploader"
                  action=""
                  :auto-upload="false"
                  :show-file-list="false"
                  :on-change="handleAvatarChange"
                  accept="image/*"
                >
                  <el-button type="primary" :icon="Camera">更换头像</el-button>
                </el-upload>
                
                <el-button
                  v-if="userStore.avatar"
                  type="danger"
                  plain
                  :icon="Delete"
                  @click="handleDeleteAvatar"
                >
                  删除头像
                </el-button>
              </div>
              
              <div v-if="avatarFile" class="avatar-preview-actions">
                <el-button type="success" :loading="uploading" @click="handleUploadAvatar">
                  确认上传
                </el-button>
                <el-button @click="cancelAvatarChange">取消</el-button>
              </div>
              
              <p class="avatar-tip">支持 JPG、PNG、GIF 格式，文件大小不超过 16MB</p>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="16" :xs="24">
          <el-card class="info-card">
            <template #header>
              <span>基本信息</span>
            </template>
            
            <el-form
              ref="formRef"
              :model="form"
              :rules="rules"
              label-width="100px"
              class="profile-form"
            >
              <el-form-item label="用户名">
                <el-input v-model="form.username" disabled />
                <span class="form-tip">用户名不可修改</span>
              </el-form-item>
              
              <el-form-item label="昵称" prop="nickname">
                <el-input
                  v-model="form.nickname"
                  placeholder="请输入昵称"
                  maxlength="50"
                  show-word-limit
                />
              </el-form-item>
              
              <el-form-item label="邮箱">
                <div class="email-display">
                  <el-input v-model="form.email" disabled />
                  <el-button type="primary" link @click="showEmailDialog = true">
                    修改邮箱
                  </el-button>
                </div>
              </el-form-item>
              
              <el-form-item label="电话" prop="phone">
                <el-input
                  v-model="form.phone"
                  placeholder="请输入电话号码"
                />
              </el-form-item>
              
              <el-form-item label="个人简介" prop="bio">
                <el-input
                  v-model="form.bio"
                  type="textarea"
                  :rows="4"
                  placeholder="写点什么介绍自己..."
                  maxlength="500"
                  show-word-limit
                />
              </el-form-item>
              
              <el-form-item>
                <el-button
                  type="primary"
                  :loading="saving"
                  @click="handleSave"
                >
                  保存修改
                </el-button>
                <el-button @click="handleReset">重置</el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </el-col>
      </el-row>
    </div>
    
    <!-- 修改邮箱对话框 -->
    <el-dialog
      v-model="showEmailDialog"
      title="修改邮箱"
      width="400px"
    >
      <el-form
        ref="emailFormRef"
        :model="emailForm"
        :rules="emailRules"
        label-width="80px"
      >
        <el-form-item label="新邮箱" prop="newEmail">
          <el-input
            v-model="emailForm.newEmail"
            placeholder="请输入新邮箱地址"
          />
        </el-form-item>
        
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="emailForm.password"
            type="password"
            placeholder="请输入当前密码验证身份"
            show-password
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showEmailDialog = false">取消</el-button>
        <el-button
          type="primary"
          :loading="updatingEmail"
          @click="handleUpdateEmail"
        >
          确认修改
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { UserFilled, Camera, Delete } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import NavBar from '@/components/NavBar.vue'

const userStore = useUserStore()

const formRef = ref(null)
const emailFormRef = ref(null)
const saving = ref(false)
const uploading = ref(false)
const updatingEmail = ref(false)
const showEmailDialog = ref(false)
const avatarFile = ref(null)
const avatarPreview = ref('')

const form = reactive({
  username: '',
  nickname: '',
  email: '',
  phone: '',
  bio: ''
})

const emailForm = reactive({
  newEmail: '',
  password: ''
})

const rules = {
  nickname: [
    { max: 50, message: '昵称最多50个字符', trigger: 'blur' }
  ],
  phone: [
    { pattern: /^[\d\-\s]+$/, message: '电话号码格式不正确', trigger: 'blur' }
  ],
  bio: [
    { max: 500, message: '个人简介最多500个字符', trigger: 'blur' }
  ]
}

const emailRules = {
  newEmail: [
    { required: true, message: '请输入新邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' }
  ]
}

const avatarUrl = computed(() => {
  if (userStore.avatar) {
    return `/api/user/avatar/${userStore.avatar}`
  }
  return ''
})

const initForm = () => {
  if (userStore.user) {
    form.username = userStore.user.username || ''
    form.nickname = userStore.user.nickname || ''
    form.email = userStore.user.email || ''
    form.phone = userStore.user.phone || ''
    form.bio = userStore.user.bio || ''
  }
}

const handleAvatarChange = (file) => {
  const isJPG = file.raw.type === 'image/jpeg'
  const isPNG = file.raw.type === 'image/png'
  const isGIF = file.raw.type === 'image/gif'
  const isLt16M = file.raw.size / 1024 / 1024 < 16

  if (!isJPG && !isPNG && !isGIF) {
    ElMessage.error('只支持 JPG、PNG、GIF 格式的图片')
    return false
  }

  if (!isLt16M) {
    ElMessage.error('图片大小不能超过 16MB')
    return false
  }

  avatarFile.value = file.raw
  avatarPreview.value = URL.createObjectURL(file.raw)
  return false
}

const cancelAvatarChange = () => {
  avatarFile.value = null
  avatarPreview.value = ''
}

const handleUploadAvatar = async () => {
  if (!avatarFile.value) return

  uploading.value = true

  try {
    const formData = new FormData()
    formData.append('avatar', avatarFile.value)

    const res = await userStore.uploadAvatar(formData)

    if (res.success) {
      ElMessage.success('头像上传成功')
      avatarFile.value = null
      avatarPreview.value = ''
    }
  } finally {
    uploading.value = false
  }
}

const handleDeleteAvatar = () => {
  ElMessageBox.confirm(
    '确定要删除头像吗？',
    '提示',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    const res = await userStore.deleteAvatar()
    if (res.success) {
      ElMessage.success('头像已删除')
    }
  }).catch(() => {})
}

const handleSave = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  saving.value = true

  try {
    const res = await userStore.updateProfile({
      nickname: form.nickname,
      phone: form.phone,
      bio: form.bio
    })

    if (res.success) {
      ElMessage.success('资料保存成功')
    }
  } finally {
    saving.value = false
  }
}

const handleReset = () => {
  initForm()
  ElMessage.info('已重置')
}

const handleUpdateEmail = async () => {
  const valid = await emailFormRef.value?.validate().catch(() => false)
  if (!valid) return

  updatingEmail.value = true

  try {
    const res = await userStore.updateEmail({
      email: emailForm.newEmail,
      password: emailForm.password
    })

    if (res.success) {
      ElMessage.success('邮箱修改成功')
      showEmailDialog.value = false
      emailForm.newEmail = ''
      emailForm.password = ''
      form.email = userStore.user.email
    }
  } finally {
    updatingEmail.value = false
  }
}

onMounted(() => {
  initForm()
})
</script>

<style scoped>
.profile-page {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.main-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.avatar-card,
.info-card {
  margin-bottom: 20px;
}

.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
}

.profile-avatar {
  margin-bottom: 20px;
  border: 3px solid #ebeef5;
}

.avatar-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 15px;
}

.avatar-uploader {
  display: flex;
  justify-content: center;
}

.avatar-preview-actions {
  display: flex;
  gap: 10px;
  margin-bottom: 10px;
}

.avatar-tip {
  font-size: 12px;
  color: #909399;
  text-align: center;
}

.profile-form {
  max-width: 500px;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-left: 10px;
}

.email-display {
  display: flex;
  align-items: center;
  gap: 10px;
}

@media (max-width: 768px) {
  .main-content {
    padding: 10px;
  }
  
  .el-col {
    margin-bottom: 15px;
  }
  
  .profile-form {
    max-width: 100%;
  }
}
</style>
