<script setup>
import { ref, computed } from "vue";
import { Plus, Upload, Picture, Delete } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/userStore'
import request from '@/utils/reques' // 根据你的实际导入路径调整

const userStore = useUserStore()

// 当前用户信息
const userInfo = computed(() => userStore.userInfo || {})

// 上传相关状态
const loading = ref(false)
const dialogVisible = ref(false)
const previewUrl = ref('')
const uploadRef = ref(null)

// 头像上传列表
const fileList = ref([])

// 当前头像URL（处理后端返回的路径）
const currentAvatar = computed(() => {
  if (!userInfo.value.url || userInfo.value.url === 'None' || userInfo.value.url === 'null') {
    return '' // 返回空字符串，使用默认头像
  }
  
  console.log('原始头像URL:', userInfo.value.url)
  
  // 如果是相对路径，拼接完整的URL
  if (userInfo.value.url.startsWith('/images/')) {
    return `http://127.0.0.1:8899${userInfo.value.url}`
  }
  
  // 如果是完整路径，直接使用
  return userInfo.value.url
})

// 文件上传前的验证
const beforeUpload = (file) => {
  // 检查文件类型
  const isImage = file.type.startsWith('image/')
  const isLt5M = file.size / 1024 / 1024 < 5

  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过 5MB!')
    return false
  }
  
  // 检查文件格式
  const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp']
  if (!allowedTypes.includes(file.type)) {
    ElMessage.error('不支持的文件格式，请上传jpg、png、gif、webp格式')
    return false
  }
  
  return true
}

// 自定义上传方法
const customUpload = async (options) => {
  const { file } = options
  
  try {
    loading.value = true
    
    // 创建FormData
    const formData = new FormData()
    formData.append('id', userInfo.value.id)
    formData.append('avatar', file)
    
    console.log('开始上传头像...', {
      id: userInfo.value.id,
      fileName: file.name,
      fileSize: file.size,
      fileType: file.type
    })
    
    // 发送请求
    const res = await request({
      url: '/login/updateAvatar',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      },
      // 上传进度
      onUploadProgress: (progressEvent) => {
        if (progressEvent.total) {
          const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total)
          console.log(`上传进度: ${percent}%`)
        }
      }
    })
    
    console.log('上传响应:', res)
    
    if (res && res.code === 1) {
     ElMessage.success('头像更新成功')
  
     // 创建新的用户信息对象
     const newUserInfo = {
       id: userInfo.value.id,
       username: userInfo.value.username,
       role: userInfo.value.role,
       ctime: userInfo.value.ctime,
       url: res.url  // 使用后端返回的新URL
       }
  
     console.log('更新用户信息:', newUserInfo)
  
     // 更新store
     userStore.setUserInfo(newUserInfo)
  
    // 可选：强制从localStorage重新读取
    // userStore.initUserInfo()
  
    // 清空文件列表
     fileList.value = []
    } else {
      ElMessage.error(res?.msg || res?.message || '上传失败')
    }
} catch (error) {
    console.error('上传失败:', error)
    ElMessage.error(error.response?.data?.msg || error.message || '上传失败，请重试')
  } finally {
    loading.value = false
  }
}

// 移除文件
const handleRemove = (file, uploadFiles) => {
  console.log('移除文件', file, uploadFiles)
}

// 文件状态改变
const handleChange = (uploadFile, uploadFiles) => {
  console.log('文件状态改变', uploadFile, uploadFiles)
  if (uploadFile.status === 'ready') {
    // 准备上传
  } else if (uploadFile.status === 'success') {
    // 上传成功
  } else if (uploadFile.status === 'fail') {
    // 上传失败
  }
}

// 预览图片
const handlePreview = (file) => {
  previewUrl.value = file.url
  dialogVisible.value = true
}

// 删除当前头像（重置为默认）
const resetAvatar = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要移除头像吗？', 
      '移除头像',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    // 这里可以调用一个删除头像的接口，如果没有则直接更新为默认
    // 假设默认头像URL为空字符串或默认头像URL
    const newUserInfo = {
      ...userInfo.value,
      url: '' // 设置为默认头像
    }
    userStore.setUserInfo(newUserInfo)
    
    ElMessage.success('已移除头像')
    
  } catch (error) {
    // 用户取消操作
    if (error !== 'cancel' && error?.type !== 'cancel') {
      console.error('移除头像失败:', error)
    }
  }
}

// 手动触发上传
const handleUpload = () => {
  if (uploadRef.value) {
    uploadRef.value.submit()
  }
}

// 清空文件列表
const clearFiles = () => {
  fileList.value = []
}
</script>

<template>
  <div class="avatar-update-container">
    <h3 class="section-title">修改头像</h3>
    <p class="section-subtitle">支持JPG、PNG、GIF、WEBP格式，文件大小不超过5MB</p>
    
    <div class="avatar-content">
      <!-- 当前头像展示 -->
      <div class="current-avatar-section">
        <h4 class="subsection-title">当前头像</h4>
        <div class="avatar-wrapper">
          <el-avatar 
            :size="150" 
            :src="currentAvatar"
            class="current-avatar"
          >
            <template #default>
              <el-icon :size="60"><Picture /></el-icon>
            </template>
          </el-avatar>
          
          <div class="avatar-actions" v-if="currentAvatar">
            <el-button 
              type="danger" 
              :icon="Delete" 
              circle 
              @click="resetAvatar"
              title="移除头像"
            />
          </div>
        </div>
        
        <div class="user-info">
          <p><span class="label">用户名：</span>{{ userInfo.username || '未登录' }}</p>
          <p><span class="label">用户ID：</span>{{ userInfo.id || '--' }}</p>
        </div>
      </div>
      
      <!-- 上传新头像 -->
      <div class="upload-section">
        <h4 class="subsection-title">上传新头像</h4>
        
        <el-upload
          ref="uploadRef"
          v-model:file-list="fileList"
          class="avatar-uploader"
          :auto-upload="false"
          :before-upload="beforeUpload"
          :http-request="customUpload"
          :on-change="handleChange"
          :on-remove="handleRemove"
          :on-preview="handlePreview"
          :limit="1"
          :multiple="false"
          list-type="picture-card"
        >
          <el-icon><Plus /></el-icon>
          <div class="upload-tip">点击选择图片</div>
        </el-upload>
        
        <div class="upload-info">
          <div class="info-item">
            <el-icon><Upload /></el-icon>
            <span>支持拖拽或点击上传</span>
          </div>
          <div class="info-item">
            <el-icon><Picture /></el-icon>
            <span>建议使用方形图片，效果更佳</span>
          </div>
        </div>
        
        <!-- 上传按钮 -->
        <div class="upload-actions" v-if="fileList.length > 0">
          <el-button 
            type="primary" 
            @click="handleUpload" 
            :loading="loading"
            size="large"
          >
            {{ loading ? '上传中...' : '开始上传' }}
          </el-button>
          <el-button 
            @click="clearFiles" 
            :disabled="loading"
            size="large"
          >
            清空
          </el-button>
        </div>
      </div>
    </div>
    
    <!-- 预览对话框 -->
    <el-dialog v-model="dialogVisible" title="图片预览" width="30%">
      <img :src="previewUrl" alt="预览图片" style="width: 100%; max-height: 500px; object-fit: contain;" />
    </el-dialog>
    
    <!-- 上传规则提示 -->
    <el-alert
      title="上传规则"
      type="info"
      :closable="false"
      show-icon
      class="upload-rules"
    >
      <ul class="rule-list">
        <li>支持格式：JPG、PNG、GIF、WEBP</li>
        <li>文件大小：不超过5MB</li>
        <li>建议尺寸：500x500像素以上方形图片</li>
        <li>上传后将自动更新头像</li>
      </ul>
    </el-alert>
  </div>
</template>

<style scoped>
.avatar-update-container {
  padding: 20px;
}

.section-title {
  margin: 0 0 8px 0;
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.section-subtitle {
  margin: 0 0 30px 0;
  font-size: 14px;
  color: #909399;
}

.avatar-content {
  display: flex;
  gap: 40px;
  flex-wrap: wrap;
  margin-bottom: 30px;
}

/* 当前头像部分 */
.current-avatar-section {
  flex: 1;
  min-width: 280px;
}

.subsection-title {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 500;
  color: #303133;
  padding-bottom: 8px;
  border-bottom: 1px solid #e4e7ed;
}

.avatar-wrapper {
  position: relative;
  width: fit-content;
  margin: 0 auto 20px;
}

.current-avatar {
  border: 4px solid #409eff;
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.2);
  transition: all 0.3s;
}

.current-avatar:hover {
  transform: scale(1.02);
  box-shadow: 0 8px 16px rgba(64, 158, 255, 0.3);
}

.avatar-actions {
  position: absolute;
  bottom: 0;
  right: 0;
  transform: translate(25%, 25%);
  z-index: 10;
}

.user-info {
  background-color: #f5f7fa;
  border-radius: 8px;
  padding: 16px;
  max-width: 280px;
  margin: 0 auto;
}

.user-info p {
  margin: 8px 0;
  font-size: 14px;
  color: #606266;
}

.user-info .label {
  color: #909399;
  margin-right: 8px;
  font-weight: 400;
}

/* 上传部分 */
.upload-section {
  flex: 2;
  min-width: 350px;
}

.avatar-uploader {
  display: flex;
  justify-content: center;
  margin-bottom: 20px;
}

:deep(.avatar-uploader .el-upload) {
  border: 2px dashed #d9d9d9;
  border-radius: 12px;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  transition: all 0.3s;
  width: 148px;
  height: 148px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

:deep(.avatar-uploader .el-upload:hover) {
  border-color: #409eff;
  background-color: #ecf5ff;
  transform: scale(1.02);
}

:deep(.avatar-uploader .el-icon) {
  font-size: 32px;
  color: #909399;
  margin-bottom: 8px;
}

.avatar-uploader .upload-tip {
  font-size: 12px;
  color: #909399;
  text-align: center;
  line-height: 1.4;
}

:deep(.avatar-uploader .el-upload-list__item) {
  transition: all 0.3s;
}

:deep(.avatar-uploader .el-upload-list__item:hover) {
  transform: scale(1.02);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.upload-info {
  background-color: #f5f7fa;
  border-radius: 8px;
  padding: 16px;
  margin: 20px 0;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 8px 0;
  font-size: 14px;
  color: #606266;
}

.info-item .el-icon {
  color: #409eff;
}

.upload-actions {
  display: flex;
  gap: 12px;
  justify-content: center;
}

/* 上传规则提示 */
.upload-rules {
  margin-top: 30px;
  max-width: 100%;
}

.rule-list {
  margin: 8px 0 0 20px;
  padding: 0;
  color: #606266;
}

.rule-list li {
  margin: 4px 0;
  font-size: 13px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .avatar-content {
    flex-direction: column;
    gap: 30px;
  }
  
  .current-avatar-section,
  .upload-section {
    min-width: 100%;
  }
  
  .avatar-wrapper {
    margin: 0 auto;
  }
}

/* 动画效果 */
:deep(.el-upload-list__item) {
  animation: slideIn 0.3s ease;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>