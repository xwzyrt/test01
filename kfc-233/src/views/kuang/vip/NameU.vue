<script setup>
import { ref } from "vue";
import { ElMessage, ElMessageBox } from 'element-plus'
import { Edit, User } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/userStore'
import { userUpdateNameService } from '@/api/user'
import { useRouter } from 'vue-router'

// 获取用户仓库
const userStore = useUserStore()
const router = useRouter()

// 表单数据
const formData = ref({
  newUsername: '',
  confirmUsername: ''
})

// 表单规则
const rules = {
  newUsername: [
    { required: true, message: '新用户名不能为空', trigger: 'blur' },
    { min: 2, max: 20, message: '用户名长度应为2-20个字符', trigger: 'blur' },
    { 
      pattern: /^[a-zA-Z0-9\u4e00-\u9fa5]+$/,
      message: '用户名只能包含字母、数字和汉字',
      trigger: 'blur'
    }
  ],
  confirmUsername: [
    { required: true, message: '请再次输入新用户名', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== formData.value.newUsername) {
          callback(new Error('两次输入的用户名不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

// 表单引用
const formRef = ref()

// 当前用户信息
const currentUser = ref({
  id: userStore.userInfo?.id || '',
  username: userStore.userInfo?.username || ''
})

// 加载状态
const loading = ref(false)

// 修改用户名
const handleUpdateName = async () => {
  if (!formRef.value) return
  
  try {
    // 表单验证
    await formRef.value.validate()
    
    // 确认修改
    await ElMessageBox.confirm(
      '确定要修改用户名吗？',
      '修改确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    loading.value = true
    
    // 调用改名接口
    const res = await userUpdateNameService({
      id: currentUser.value.id,
      username: formData.value.newUsername
    })
    
    // 处理响应
    if (res && res.code === 1) {
      // 更新本地存储的用户信息
      const updatedUserInfo = {
        ...userStore.userInfo,
        username: formData.value.newUsername
      }
      userStore.setUserInfo(updatedUserInfo)
      
      ElMessage.success('用户名修改成功')
      
      // 清空表单
      formData.value = {
        newUsername: '',
        confirmUsername: ''
      }
      
      // 可选：延迟跳转回个人中心
      setTimeout(() => {
        router.push('/zhuye')
      }, 1500)
    } else {
      ElMessage.error(res?.message || '修改失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('修改用户名失败:', error)
      ElMessage.error(error?.message || '修改失败，请重试')
    }
  } finally {
    loading.value = false
  }
}

// 取消修改
const handleCancel = () => {
  ElMessageBox.confirm('确定要取消修改吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '再想想',
    type: 'info'
  })
    .then(() => {
      router.back() // 返回上一页
    })
    .catch(() => {})
}

// 重置表单
const resetForm = () => {
  formData.value = {
    newUsername: '',
    confirmUsername: ''
  }
  if (formRef.value) {
    formRef.value.clearValidate()
  }
}
</script>

<template>
  <div class="update-name-container">
    <!-- 头部 -->
    <div class="header">
      <el-page-header :icon="Edit" @back="handleCancel">
        <template #content>
          <span class="text-large font-600 mr-3"> 修改用户名 </span>
        </template>
      </el-page-header>
    </div>

    <!-- 主要内容区域 -->
    <div class="content">
      <!-- 当前用户名显示 -->
      <el-card class="current-info-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>当前用户信息</span>
          </div>
        </template>
        <div class="current-info">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="用户ID">
              <el-tag size="small">{{ currentUser.id }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="当前用户名">
              <el-tag type="success">{{ currentUser.username }}</el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </el-card>

      <!-- 修改表单 -->
      <el-card class="form-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>设置新用户名</span>
          </div>
        </template>

        <el-form
          ref="formRef"
          :model="formData"
          :rules="rules"
          label-width="120px"
          label-position="left"
          status-icon
        >
          <el-form-item label="新用户名" prop="newUsername">
            <el-input
              v-model="formData.newUsername"
              :prefix-icon="User"
              placeholder="请输入新用户名"
              clearable
              show-word-limit
              maxlength="20"
            >
              <template #append>
                <el-tooltip
                  content="用户名长度2-20位，支持字母、数字和汉字"
                  placement="top"
                >
                  <el-icon><Edit /></el-icon>
                </el-tooltip>
              </template>
            </el-input>
          </el-form-item>

          <el-form-item label="确认新用户名" prop="confirmUsername">
            <el-input
              v-model="formData.confirmUsername"
              :prefix-icon="User"
              placeholder="请再次输入新用户名"
              clearable
              show-word-limit
              maxlength="20"
            />
          </el-form-item>

          <el-form-item>
            <div class="form-tips">
              <el-alert
                title="用户名修改后，下次登录请使用新用户名"
                type="warning"
                :closable="false"
                show-icon
              />
            </div>
          </el-form-item>

          <el-form-item>
            <div class="form-actions">
              <el-button
                type="primary"
                :loading="loading"
                @click="handleUpdateName"
                :icon="Edit"
              >
                确认修改
              </el-button>
              <el-button @click="resetForm" :disabled="loading">
                重置
              </el-button>
              <el-button @click="handleCancel" :disabled="loading">
                取消
              </el-button>
            </div>
          </el-form-item>
        </el-form>
      </el-card>

      <!-- 注意事项 -->
      <el-card class="tips-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>注意事项</span>
          </div>
        </template>
        <div class="tips-content">
          <el-timeline>
            <el-timeline-item
              type="primary"
              :hollow="true"
              timestamp="用户名规则"
            >
              用户名长度2-20位，支持字母、数字和汉字组合
            </el-timeline-item>
            <el-timeline-item
              type="success"
              :hollow="true"
              timestamp="修改影响"
            >
              修改用户名后，您的个人资料将同步更新
            </el-timeline-item>
            <el-timeline-item
              type="warning"
              :hollow="true"
              timestamp="登录提示"
            >
              下次登录时请使用新用户名
            </el-timeline-item>
            <el-timeline-item
              type="danger"
              :hollow="true"
              timestamp="历史记录"
            >
              修改用户名不会影响您之前发布的记录
            </el-timeline-item>
          </el-timeline>
        </div>
      </el-card>
    </div>
  </div>
</template>

<style scoped>
.update-name-container {
  min-height: 100vh;
  background-color: #f5f7fa;
  padding: 20px;
}

.header {
  margin-bottom: 20px;
  padding: 0 10px;
}

.content {
  max-width: 800px;
  margin: 0 auto;
}

.current-info-card,
.form-card,
.tips-card {
  margin-bottom: 20px;
  border-radius: 8px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: bold;
  color: #303133;
}

.current-info {
  padding: 10px 0;
}

.form-tips {
  margin: 20px 0;
}

.form-actions {
  display: flex;
  gap: 15px;
  justify-content: center;
  margin-top: 20px;
  width: 100%;
}

.form-actions .el-button {
  min-width: 120px;
}

.tips-content {
  padding: 10px;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .update-name-container {
    padding: 10px;
  }
  
  .form-actions {
    flex-direction: column;
  }
  
  .form-actions .el-button {
    width: 100%;
  }
  
  .el-form-item {
    margin-bottom: 20px;
  }
  
  :deep(.el-form-item__label) {
    text-align: left;
    padding: 0 0 8px 0;
  }
}
</style>