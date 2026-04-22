<script setup>
import { userRegisterService, userLoginService } from '@/api/user'
import { ref, watch } from "vue";
import { User, Lock } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/userStore'
import { useRouter } from 'vue-router'

//定义仓库名
const userStore = useUserStore()
//定义路由名
const router = useRouter()
//登录注册切换
const isRegister = ref(true)
//获取整个表单元素
const form = ref()
//单选框的值
const radio1 = ref('1')

//注册相关的表单
const formModel = ref({
  username: '',
  password:'',
  repassword:''
})

//整个注册表单的规则
const rules = {
  username:[
    { required: true, message: '名字不能为空', trigger: 'change' },
  ],
  password:[
    { required: true, message: '密码不能为空', trigger: 'blur' },
    {
      pattern: /^\S{6,15}$/,
      message: '密码必须是6-15位的非空字符',
      trigger: 'change'
    }
  ],
  repassword:[
    { required: true, message: '密码不能为空', trigger: 'blur' },
    {
      pattern: /^\S{6,15}$/,
      message: '密码必须是6-15的非空字符',
      trigger: 'blur'
    },
    {
      validator: (rule, value, callback) => {
        if (value !== formModel.value.password) {
          callback(new Error('两次输入密码不一致!'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

// 安全的 base64 编码函数（支持中文）
const safeBtoa = (str) => {
  try {
    // 先将字符串转换为 UTF-8 编码的字节数组
    const utf8Bytes = new TextEncoder().encode(str)
    // 将字节数组转换为二进制字符串
    let binaryString = ''
    for (let i = 0; i < utf8Bytes.length; i++) {
      binaryString += String.fromCharCode(utf8Bytes[i])
    }
    // 使用 btoa 编码
    return btoa(binaryString)
  } catch (error) {
    console.error('base64编码失败:', error)
    // 降级方案：使用简单的编码
    return encodeURIComponent(str)
  }
}

// 生成临时token的函数
const generateTempToken = (userData) => {
  const timestamp = Date.now()
  const randomStr = Math.random().toString(36).substring(2, 15)
  const tokenData = `${userData.id}_${userData.username}_${timestamp}_${randomStr}`
  return safeBtoa(tokenData)
}

//注册函数
const register = async () => {
  try {
    await form.value.validate()
    console.log("注册开始")
    
    const res = await userRegisterService(formModel.value)
    console.log('注册响应:', res)
    
    if (res && res.code === 1) {
      ElMessage({
        message: '注册成功',
        type: 'success',
        duration: 2000,
        showClose: true
      })
      
      isRegister.value = false
      formModel.value = {
        username: '',
        password: '',
        repassword: ''
      }
    } else {
      ElMessage.error(res?.message || '注册失败')
    }
  } catch (error) {
    console.error('注册失败:', error)
    ElMessage.error(error?.message || '注册失败，请重试')
  }
}

//登录函数
const login = async () => {
  try {
    await form.value.validate()
    console.log("登录开始")
    
    // 准备登录数据
    const loginData = {
      username: formModel.value.username,
      password: formModel.value.password,
      role: radio1.value
    }
    
    // 调用登录api
    const res = await userLoginService(loginData)
    console.log('登录响应:', res)
    
    // 验证响应格式
    if (!res || typeof res !== 'object') {
      ElMessage.error('服务器返回格式错误')
      return
    }
    
    // 验证响应码
    if (res.code !== 1) {
      ElMessage.error(res.message || '登录失败')
      return
    }
    
    // 验证数据格式
    if (!res.data) {
      ElMessage.error('登录响应缺少用户数据')
      return
    }
    
    // 验证必要字段
    const requiredFields = ['id', 'username', 'role']
    const missingFields = requiredFields.filter(field => !res.data[field])
    
    if (missingFields.length > 0) {
      console.error('缺少必要字段:', missingFields)
      ElMessage.error('服务器返回的用户数据不完整，请稍后重试')
      return
    }
    
    // 验证字段值是否有效
    if (!res.data.username || !res.data.id) {
      ElMessage.error('用户数据无效')
      return
    }
    
    // 验证角色是否匹配（可选）
    if (res.data.role !== radio1.value) {
      console.warn('角色不匹配：前端选择', radio1.value, '后端返回', res.data.role)
      return ElMessage.error('角色验证失败')
    }
    
    // 数据格式验证通过，保存用户信息
    try {
      // 处理URL字段（将"None"字符串转换为空字符串）
      const userUrl = res.data.url === 'None' ? '' : (res.data.url || '')
      
      // 构建用户信息对象
      const userInfoData = {
        id: res.data.id,
        username: res.data.username,
        role: res.data.role,
        ctime: res.data.ctime || new Date().toISOString(),
        url: userUrl
      }
      
      // 存储token（如果有）
      if (res.data.token) {
        userStore.setToken(res.data.token)
      } else {
        // 如果没有token，使用安全的token生成函数
        const tempToken = generateTempToken(userInfoData)
        userStore.setToken(tempToken)
      }
      
      // 存储完整的用户信息
      userStore.setUserInfo(userInfoData)
      
      // 存储角色
      userStore.setRole(res.data.role)
      
      // 可选：存储到localStorage的额外验证（确保中文能正确存储）
      const storedData = {
        token: userStore.token,
        userInfo: userInfoData,
        role: userStore.role
      }
      localStorage.setItem('login_verification', JSON.stringify(storedData))
      
      ElMessage.success('登录成功')
      
      // 根据角色跳转到不同页面
      if (res.data.role === '0') {
        // 管理员跳转到管理员页面
        router.push('/admin')
      } else {
        // 普通用户跳转到主页
        router.push('/zhuye')
      }
      
    } catch (storageError) {
      console.error('存储用户信息失败:', storageError)
      // 更详细的错误信息
      if (storageError instanceof DOMException && storageError.name === 'InvalidCharacterError') {
        ElMessage.error('用户信息包含特殊字符，存储失败')
      } else {
        ElMessage.error('保存用户信息失败：' + (storageError.message || '未知错误'))
      }
      return
    }
    
  } catch (error) {
    console.error('登录失败:', error)
    
    // 更详细的错误处理
    if (error.response) {
      ElMessage.error(`服务器错误: ${error.response.status}`)
    } else if (error.request) {
      ElMessage.error('网络错误，请检查网络连接')
    } else {
      ElMessage.error(error.message || '登录失败，请重试')
    }
  }
}

// 在组件挂载时初始化
const initUserStore = () => {
  // 如果store有初始化方法，调用它
  if (userStore.initUserInfo) {
    userStore.initUserInfo()
  }
}

// 调用初始化
initUserStore()

//切换页面时，重置表单
watch(isRegister, () => {
  formModel.value = {
    username: '',
    password: '',
    repassword: '',
  }
})
</script>

<template>
  <el-row class="login-page">
    <el-col :span="12" class="bg"></el-col>
    <el-col :span="6" :offset="3" class="form">
      <!--注册页-->
      <el-form :model="formModel" :rules="rules" ref="form" size="large" autocomplete="off" v-if="isRegister">
        <el-form-item>
          <h1>注册</h1>
        </el-form-item>
        <el-form-item prop="username">
          <el-input v-model="formModel.username" :prefix-icon="User" placeholder="请输入用户名"></el-input>
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="formModel.password"
            :prefix-icon="Lock"
            type="password"
            placeholder="请输入密码"
          ></el-input>
        </el-form-item>
        <el-form-item prop="repassword">
          <el-input
            v-model="formModel.repassword"
            :prefix-icon="Lock"
            type="password"
            placeholder="请输入再次密码"
          ></el-input>
        </el-form-item>
        <el-form-item>
          <el-button @click="register" class="button" type="primary" auto-insert-space>
            注册
          </el-button>
        </el-form-item>
        <el-form-item class="flex">
          <el-link type="info" :underline="false" @click="isRegister = false">
            ← 返回
          </el-link>
        </el-form-item>
      </el-form>

      <!--登录页-->
      <el-form :model="formModel" :rules="rules" ref="form" size="large" autocomplete="off" v-else>
        <el-form-item>
          <h1>登录</h1>
        </el-form-item>
        <el-form-item prop="username">
          <el-input v-model="formModel.username" :prefix-icon="User" placeholder="请输入用户名"></el-input>
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="formModel.password"
            name="password"
            :prefix-icon="Lock"
            type="password"
            placeholder="请输入密码"
          ></el-input>
        </el-form-item>
        <el-form-item class="flex">
            <div class="mb-2 ml-4">
                <el-radio-group v-model="radio1">
                <el-radio value="0" size="large">管理员</el-radio>
                <el-radio value="1" size="large">用户</el-radio>
                </el-radio-group>
             </div>
        </el-form-item>
        <el-form-item>
          <el-button @click="login" class="button" type="primary" auto-insert-space
            >登录</el-button
          >
        </el-form-item>
        <el-form-item class="flex">
          <el-link type="info" :underline="false" @click="isRegister = true">
            注册 →
          </el-link>
        </el-form-item>
      </el-form>
    </el-col>
  </el-row>
</template>

<style  scoped>
.login-page {
  height: 100vh;
  display: flex;
  align-items: center;
  background-color: #f5f7fa;
}

.bg {
  background: url('@/assests/猫猫.jpg') no-repeat center/cover;
  height: 100%;
}

.form {
  background: white;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.flex {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.button {
  width: 100%;
}

h1 {
  margin: 0;
  color: #333;
  font-size: 24px;
}
</style>