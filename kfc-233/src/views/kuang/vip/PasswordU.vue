<script setup>
import { ref } from "vue";
import { Lock } from '@element-plus/icons-vue'
import { ElMessage,ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/userStore'
import { useRouter } from 'vue-router'
import request from '@/utils/reques' // 导入你的axios实例

// 获取用户store和路由
const userStore = useUserStore()
const router = useRouter()

// 获取表单元素引用
const form = ref()

// 密码修改表单数据
const formModel = ref({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

// 密码修改表单规则
const rules = {
  oldPassword: [
    { required: true, message: '原密码不能为空', trigger: 'blur' },
    {
      pattern: /^\S{6,15}$/,
      message: '密码必须是6-15位的非空字符',
      trigger: 'change'
    }
  ],
  newPassword: [
    { required: true, message: '新密码不能为空', trigger: 'blur' },
    {
      pattern: /^\S{6,15}$/,
      message: '密码必须是6-15位的非空字符',
      trigger: 'change'
    },
    {
      validator: (rule, value, callback) => {
        if (value === formModel.value.oldPassword) {
          callback(new Error('新密码不能与原密码相同'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ],
  confirmPassword: [
    { required: true, message: '确认密码不能为空', trigger: 'blur' },
    {
      pattern: /^\S{6,15}$/,
      message: '密码必须是6-15位的非空字符',
      trigger: 'blur'
    },
    {
      validator: (rule, value, callback) => {
        if (value !== formModel.value.newPassword) {
          callback(new Error('两次输入密码不一致!'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

// 显示/隐藏密码的控制
const showOldPassword = ref(false)
const showNewPassword = ref(false)
const showConfirmPassword = ref(false)

// 加载状态
const loading = ref(false)

// 修改密码函数
const updatePassword = async () => {
  try {
    // 表单验证
    await form.value.validate()
    
    // 检查用户是否登录
    if (!userStore.userInfo || !userStore.userInfo.id) {
      ElMessage.error('用户未登录，请先登录')
      router.push('/login')
      return
    }

    // 确认对话框
    await ElMessageBox.confirm(
      '确定要修改密码吗？修改后需要重新登录。',
      '确认修改',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    loading.value = true
    
    // 准备请求数据 - 使用 form-data 格式
    const formData = new FormData()
    formData.append('id', userStore.userInfo.id)
    formData.append('password', formModel.value.newPassword)
    
    console.log('发送修改密码请求:', {
      id: userStore.userInfo.id,
      password: '***' // 不打印实际密码
    })
    
    // 发送请求
    const res = await request({
      url: '/login/updatePassword',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    
    console.log('修改密码响应:', res)
    
    // 处理响应
    if (res && res.code === 1) {
      ElMessage({
        message: '密码修改成功，请重新登录',
        type: 'success',
        duration: 2000,
        showClose: true
      })
      
      // 清除用户信息（登出）
      userStore.clearUserInfo()
      
      // 延迟跳转到登录页
      setTimeout(() => {
        router.push('/login')
      }, 1500)
    } else {
      ElMessage.error(res?.message || '修改失败')
    }
  } catch (error) {
    // 用户取消操作
    if (error === 'cancel' || error?.type === 'cancel') {
      return
    }
    
    console.error('修改密码失败:', error)
    
    // 更详细的错误处理
    if (error.response) {
      ElMessage.error(`服务器错误: ${error.response.status}`)
    } else if (error.request) {
      ElMessage.error('网络错误，请检查网络连接')
    } else {
      ElMessage.error(error.message || '修改失败，请重试')
    }
  } finally {
    loading.value = false
  }
}

// 重置表单
const resetForm = () => {
  formModel.value = {
    oldPassword: '',
    newPassword: '',
    confirmPassword: ''
  }
  // 如果有表单验证，清除验证状态
  if (form.value) {
    form.value.clearValidate()
  }
}

// 返回上一页
const goBack = () => {
  router.back()
}

// 检查是否已登录
const checkLogin = () => {
  if (!userStore.userInfo || !userStore.userInfo.id) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return false
  }
  return true
}

// 页面加载时检查登录状态
checkLogin()
</script>

<template>
  <div class="change-password-page">
    <div class="password-card">
      <!-- 头部 -->
      <div class="header">
        <h2>修改密码</h2>
        <p class="subtitle">为了账号安全，请定期修改密码</p>
      </div>
      
      <!-- 密码修改表单 -->
      <el-form 
        :model="formModel" 
        :rules="rules" 
        ref="form" 
        size="large" 
        autocomplete="off"
        label-position="top"
      >
        <!-- 原密码 -->
        <el-form-item label="原密码" prop="oldPassword">
          <el-input
            v-model="formModel.oldPassword"
            :prefix-icon="Lock"
            :type="showOldPassword ? 'text' : 'password'"
            placeholder="请输入原密码"
            show-password
            @keyup.enter="updatePassword"
          >
            <template #suffix>
              <el-icon @click="showOldPassword = !showOldPassword" class="password-eye">
                <component :is="showOldPassword ? 'View' : 'Hide'" />
              </el-icon>
            </template>
          </el-input>
        </el-form-item>

        <!-- 新密码 -->
        <el-form-item label="新密码" prop="newPassword">
          <el-input
            v-model="formModel.newPassword"
            :prefix-icon="Lock"
            :type="showNewPassword ? 'text' : 'password'"
            placeholder="请输入新密码"
            show-password
            @keyup.enter="updatePassword"
          >
            <template #suffix>
              <el-icon @click="showNewPassword = !showNewPassword" class="password-eye">
                <component :is="showNewPassword ? 'View' : 'Hide'" />
              </el-icon>
            </template>
          </el-input>
          <div class="password-tip">密码必须是6-15位的非空字符</div>
        </el-form-item>

        <!-- 确认新密码 -->
        <el-form-item label="确认新密码" prop="confirmPassword">
          <el-input
            v-model="formModel.confirmPassword"
            :prefix-icon="Lock"
            :type="showConfirmPassword ? 'text' : 'password'"
            placeholder="请再次输入新密码"
            show-password
            @keyup.enter="updatePassword"
          >
            <template #suffix>
              <el-icon @click="showConfirmPassword = !showConfirmPassword" class="password-eye">
                <component :is="showConfirmPassword ? 'View' : 'Hide'" />
              </el-icon>
            </template>
          </el-input>
        </el-form-item>

        <!-- 按钮组 -->
        <el-form-item>
          <div class="button-group">
            <el-button 
              @click="updatePassword" 
              type="primary" 
              :loading="loading"
              class="submit-btn"
            >
              {{ loading ? '修改中...' : '确认修改' }}
            </el-button>
            <el-button 
              @click="resetForm" 
              :disabled="loading"
              class="reset-btn"
            >
              重置
            </el-button>
          </div>
        </el-form-item>

        <!-- 返回链接 -->
        <el-form-item>
          <div class="footer-links">
            <el-link type="info" :underline="false" @click="goBack">
              ← 返回
            </el-link>
            <el-link type="primary" :underline="false" @click="router.push('/zhuye')">
              去首页 →
            </el-link>
          </div>
        </el-form-item>
      </el-form>

      <!-- 安全提示 -->
      <div class="security-tip">
        <el-alert
          title="安全提示"
          type="warning"
          :closable="false"
          show-icon
        >
          <p>1. 密码不要与其他网站重复</p>
          <p>2. 建议使用字母、数字、符号的组合</p>
          <p>3. 定期更换密码可以有效保护账号安全</p>
        </el-alert>
      </div>
    </div>
  </div>
</template>

<style scoped>
.change-password-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.password-card {
  width: 100%;
  max-width: 500px;
  background: white;
  border-radius: 12px;
  padding: 40px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  animation: slideUp 0.5s ease;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.header {
  text-align: center;
  margin-bottom: 30px;
}

.header h2 {
  margin: 0 0 8px 0;
  color: #333;
  font-size: 28px;
  font-weight: 600;
}

.subtitle {
  margin: 0;
  color: #666;
  font-size: 14px;
}

:deep(.el-form-item__label) {
  font-weight: 500;
  color: #333;
  padding-bottom: 4px;
}

.password-tip {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.password-eye {
  cursor: pointer;
  color: #999;
  transition: color 0.3s;
}

.password-eye:hover {
  color: #667eea;
}

.button-group {
  display: flex;
  gap: 12px;
  width: 100%;
  margin-top: 10px;
}

.submit-btn {
  flex: 2;
  height: 44px;
  font-size: 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  transition: all 0.3s;
}

.submit-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
}

.submit-btn:active {
  transform: translateY(0);
}

.reset-btn {
  flex: 1;
  height: 44px;
  font-size: 16px;
}

.footer-links {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  margin-top: 10px;
}

.footer-links .el-link {
  font-size: 14px;
}

.footer-links .el-link:hover {
  color: #667eea;
}

.security-tip {
  margin-top: 30px;
}

:deep(.el-alert) {
  border-radius: 8px;
}

:deep(.el-alert__title) {
  font-weight: 600;
  margin-bottom: 8px;
}

:deep(.el-alert p) {
  margin: 4px 0;
  font-size: 13px;
  color: #666;
}

/* 响应式设计 */
@media (max-width: 640px) {
  .password-card {
    padding: 30px 20px;
  }
  
  .header h2 {
    font-size: 24px;
  }
  
  .button-group {
    flex-direction: column;
  }
  
  .submit-btn, .reset-btn {
    width: 100%;
  }
}

/* 自定义滚动条 */
.change-password-page::-webkit-scrollbar {
  width: 6px;
}

.change-password-page::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.change-password-page::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.change-password-page::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style>

