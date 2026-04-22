import axios from 'axios'
import { useUserStore } from '@/stores/userStore'
import { ElMessage } from 'element-plus'
import router from '@/router'

const baseURL = 'http://127.0.0.1:8899'

const instance = axios.create({
  // TODO 1. 基础地址，超时时间
  baseURL,
  timeout: 1000
})

instance.interceptors.request.use(
  (config) => {
    // TODO 2. 携带token
     const userStore = useUserStore()
    if (userStore.token) {
      config.headers.Authorization = userStore.token
    }
    return config
  },
  (err) => Promise.reject(err)
)

instance.interceptors.response.use(
  (res) => {
    const data = res.data
    
    // 处理 JSON 响应
    if (data && typeof data === 'object') {
      // 判断是否成功
      if (data.code === 1) {  // 你的成功码是 1
        // 可选：显示成功消息
        // ElMessage({ message: data.message || '操作成功', type: 'success' })
        return data  // 返回整个响应数据
      } else {
        // 业务失败
        ElMessage({ 
          message: data.message || '操作失败', 
          type: 'error' 
        })
        return Promise.reject(data)
      }
    }
    
    // 如果不是 JSON，按原逻辑处理
    if (res.data.code === 0) {
      return res
    }
    ElMessage({ message: res.data.message || '服务异常', type: 'error' })
    return Promise.reject(res.data)
  },
  (err) => {
    ElMessage({ 
      message: err.response?.data?.message || '服务异常', 
      type: 'error' 
    })
    console.log(err)
    if (err.response?.status === 401) {
      router.push('/login')
    }
    return Promise.reject(err)
  }
)

export default instance
export {baseURL}