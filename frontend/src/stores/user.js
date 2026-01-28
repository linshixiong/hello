import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import request from '@/utils/request'

export const useUserStore = defineStore('user', () => {
  // State
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || '')
  const refreshToken = ref(localStorage.getItem('refreshToken') || '')
  
  // Getters
  const isLoggedIn = computed(() => !!token.value)
  const username = computed(() => user.value?.username || '')
  const nickname = computed(() => user.value?.nickname || user.value?.username || '')
  const avatar = computed(() => user.value?.avatar || '')
  const email = computed(() => user.value?.email || '')
  
  // Actions
  const setUser = (userData) => {
    user.value = userData
  }
  
  const setToken = (newToken) => {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }
  
  const setRefreshToken = (newRefreshToken) => {
    refreshToken.value = newRefreshToken
    localStorage.setItem('refreshToken', newRefreshToken)
  }
  
  // 登录
  const login = async (credentials) => {
    const res = await request.post('/api/auth/login', credentials)
    if (res.success) {
      const { user: userData, access_token, refresh_token } = res.data
      setUser(userData)
      setToken(access_token)
      setRefreshToken(refresh_token)
    }
    return res
  }
  
  // 注册
  const register = async (data) => {
    const res = await request.post('/api/auth/register', data)
    if (res.success) {
      const { user: userData, access_token, refresh_token } = res.data
      setUser(userData)
      setToken(access_token)
      setRefreshToken(refresh_token)
    }
    return res
  }
  
  // 获取用户信息
  const fetchUserInfo = async () => {
    if (!token.value) return
    try {
      const res = await request.get('/api/user/profile')
      if (res.success) {
        setUser(res.data.user)
      }
    } catch (error) {
      // 如果获取失败，清除token
      if (error.response?.status === 401) {
        logout()
      }
    }
  }
  
  // 更新用户信息
  const updateProfile = async (data) => {
    const res = await request.put('/api/user/profile', data)
    if (res.success) {
      setUser(res.data.user)
    }
    return res
  }
  
  // 更新邮箱
  const updateEmail = async (data) => {
    const res = await request.put('/api/user/email', data)
    if (res.success) {
      setUser(res.data.user)
    }
    return res
  }
  
  // 修改密码
  const changePassword = async (data) => {
    return await request.put('/api/user/password', data)
  }
  
  // 上传头像
  const uploadAvatar = async (formData) => {
    const res = await request.post('/api/user/avatar', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    if (res.success) {
      // 更新本地用户头像
      if (user.value) {
        user.value.avatar = res.data.avatar
      }
    }
    return res
  }
  
  // 删除头像
  const deleteAvatar = async () => {
    const res = await request.delete('/api/user/avatar')
    if (res.success && user.value) {
      user.value.avatar = null
    }
    return res
  }
  
  // 退出登录
  const logout = () => {
    user.value = null
    token.value = ''
    refreshToken.value = ''
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
  }
  
  // 初始化（页面刷新时调用）
  const init = async () => {
    if (token.value) {
      await fetchUserInfo()
    }
  }
  
  return {
    user,
    token,
    refreshToken,
    isLoggedIn,
    username,
    nickname,
    avatar,
    email,
    login,
    register,
    fetchUserInfo,
    updateProfile,
    updateEmail,
    changePassword,
    uploadAvatar,
    deleteAvatar,
    logout,
    init,
    setUser,
    setToken,
    setRefreshToken
  }
})
