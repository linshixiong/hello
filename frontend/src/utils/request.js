import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

// 创建axios实例
const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 不需要token的请求白名单（部分匹配）
const whiteList = ['/api/auth/login', '/api/auth/register', '/api/auth/forgot-password', '/api/auth/reset-password', '/api/auth/verify-reset-token']

// 从localStorage获取token
const getToken = () => {
  return localStorage.getItem('token') || ''
}

// 检查URL是否在白名单中
const isInWhiteList = (url) => {
  return whiteList.some(path => url.includes(path))
}

// 请求拦截器
request.interceptors.request.use(
  (config) => {
    // 白名单请求不需要token
    if (!isInWhiteList(config.url)) {
      const token = getToken()
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
        console.log('Adding token to request:', config.url, token.substring(0, 20) + '...')
      } else {
        console.log('No token found for:', config.url)
      }
    } else {
      console.log('WhiteList URL, no token needed:', config.url)
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  (response) => {
    const res = response.data
    
    // 如果响应成功但没有success字段，直接返回
    if (res.success === undefined) {
      return res
    }
    
    // 请求成功
    if (res.success) {
      return res
    }
    
    // 请求失败
    ElMessage.error(res.message || '请求失败')
    return Promise.reject(new Error(res.message || '请求失败'))
  },
  (error) => {
    const { response } = error
    
    if (response) {
      const { status, data } = response
      
      switch (status) {
        case 400:
          ElMessage.error(data?.message || '请求参数错误')
          break
        case 401:
          ElMessage.error(data?.message || '登录已过期，请重新登录')
          // 清除用户状态并跳转到登录页
          try {
            const userStore = useUserStore()
            userStore.logout()
          } catch (e) {
            localStorage.removeItem('token')
            localStorage.removeItem('refreshToken')
          }
          window.location.href = '/login'
          break
        case 403:
          ElMessage.error(data?.message || '没有权限执行此操作')
          break
        case 404:
          ElMessage.error(data?.message || '请求的资源不存在')
          break
        case 409:
          ElMessage.error(data?.message || '资源冲突')
          break
        case 422:
          ElMessage.error(data?.message || '请求参数错误')
          break
        case 500:
          ElMessage.error('服务器内部错误')
          break
        default:
          ElMessage.error(data?.message || '网络错误')
      }
    } else {
      ElMessage.error('网络连接失败，请检查网络')
    }
    
    return Promise.reject(error)
  }
)

export default request
