import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUserStore = defineStore('user', () => {
  // 定义响应式数据
  const token = ref('')
  const userInfo = ref({})
  const role = ref('') // 存储用户角色

  // 设置token
  const setToken = (newToken) => {
    token.value = newToken
    // 可选：存储到localStorage实现持久化
    localStorage.setItem('user_token', newToken)
  }

  // 设置用户信息
  const setUserInfo = (info) => {
       // 使用展开运算符创建新对象，确保触发响应式更新
    userInfo.value = { ...info }
    localStorage.setItem('user_info', JSON.stringify(info))
    console.log('用户信息已更新:', userInfo.value) // 调试用
  }

  // 设置用户角色
  const setRole = (userRole) => {
    role.value = userRole
    localStorage.setItem('user_role', userRole)
  }

  // 清除用户信息（登出时使用）
  const clearUserInfo = () => {
    token.value = ''
    userInfo.value = {}
    role.value = ''
    localStorage.removeItem('user_token')
    localStorage.removeItem('user_info')
    localStorage.removeItem('user_role')
  }

  // 初始化时从localStorage读取数据
  const initUserInfo = () => {
    const storedToken = localStorage.getItem('user_token')
    const storedUserInfo = localStorage.getItem('user_info')
    const storedRole = localStorage.getItem('user_role')
    
    if (storedToken) token.value = storedToken
   if (storedUserInfo) {
      try {
        userInfo.value = JSON.parse(storedUserInfo)
        console.log('从localStorage读取用户信息:', userInfo.value)
      } catch (e) {
        console.error('解析用户信息失败:', e)
      }
    }
    if (storedRole) role.value = storedRole
  }
  

  return {
    token,
    userInfo,
    role,
    setToken,
    setUserInfo,
    setRole,
    clearUserInfo,
    initUserInfo
  }
})