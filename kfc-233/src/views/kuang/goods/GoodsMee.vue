<script setup>
//商品发布页
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/userStore'
import { useRouter } from 'vue-router'
import request from '@/utils/reques'

const router = useRouter()
const userStore = useUserStore()

// 表单数据
const goodsForm = reactive({
  goods_name: '',
  goods_price: '',
  goods_intro: '',
  user_id: userStore.userInfo?.id || ''
})

// 表单校验规则
const rules = {
  goods_name: [
    { required: true, message: '请输入商品名称', trigger: 'blur' },
    { min: 2, max: 50, message: '长度在 2 到 50 个字符', trigger: 'blur' }
  ],
  goods_price: [
    { required: true, message: '请输入商品价格', trigger: 'blur' },
    { 
      validator: (rule, value, callback) => {
        if (!value) {
          callback(new Error('请输入商品价格'))
        } else if (!/^\d+(\.\d{1,2})?$/.test(value)) {
          callback(new Error('请输入正确的价格格式（最多两位小数）'))
        } else if (parseFloat(value) <= 0) {
          callback(new Error('价格必须大于0'))
        } else {
          callback()
        }
      }, 
      trigger: 'blur' 
    }
  ],
  goods_intro: [
    { max: 200, message: '商品介绍不能超过200个字符', trigger: 'blur' }
  ]
}

// 图片上传相关
const imageUrl = ref('')
const uploadRef = ref(null)
const fileList = ref([])

// 表单ref
const formRef = ref(null)

// 提交状态
const submitting = ref(false)

// 图片上传前校验
const beforeImageUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt5M = file.size / 1024 / 1024 < 5

  if (!isImage) {
    ElMessage.error('只能上传图片文件！')
    return false
  }
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过 5MB！')
    return false
  }
  return true
}

// 图片选择变化处理
const handleImageChange = (uploadFile) => {
  // 文件选择时的处理
  if (uploadFile.status === 'ready') {
    // 可以在这里做预览
    if (uploadFile.raw) {
      const url = URL.createObjectURL(uploadFile.raw)
      imageUrl.value = url
    }
  }
}

// 移除图片
const handleImageRemove = () => {
  imageUrl.value = ''
  fileList.value = []
}

// 提交表单
const submitForm = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        submitting.value = true
        
        // 创建FormData对象
        const formData = new FormData()
        formData.append('goods_name', goodsForm.goods_name)
        formData.append('goods_price', goodsForm.goods_price)
        formData.append('goods_intro', goodsForm.goods_intro || '')
        formData.append('user_id', userStore.userInfo.id)
        
        // 如果有选择图片，添加到formData
        if (fileList.value.length > 0 && fileList.value[0].raw) {
          formData.append('goods_image', fileList.value[0].raw)
        }

        // 发送请求 - 注意：request会处理baseURL，所以这里只需要写相对路径
        const response = await request({
          url: '/goods/add',
          method: 'post',
          data: formData,
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })

        if (response.code === 1) {
          ElMessage.success('商品上架成功！')
          
          // 询问是否继续上架
          ElMessageBox.confirm('商品上架成功，是否继续上架其他商品？', '提示', {
            confirmButtonText: '继续上架',
            cancelButtonText: '返回商品列表',
            type: 'success'
          }).then(() => {
            // 重置表单
            resetForm()
          }).catch(() => {
            // 跳转到商品列表页
            router.push('/user/products')
          })
        } else {
          ElMessage.error(response.message || '商品上架失败')
        }
      } catch (error) {
        console.error('上架失败:', error)
        ElMessage.error(error.response?.data?.message || '商品上架失败，请重试')
      } finally {
        submitting.value = false
      }
    } else {
      ElMessage.warning('请完善商品信息')
      return false
    }
  })
}

// 重置表单
const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
  // 清空图片
  imageUrl.value = ''
  fileList.value = []
  // 重新设置user_id
  goodsForm.user_id = userStore.userInfo?.id || ''
}

// 取消返回
const cancel = () => {
  ElMessageBox.confirm('确定离开吗？已填写的信息将不会保存', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '继续编辑',
    type: 'warning'
  }).then(() => {
    router.back()
  }).catch(() => {})
}

// 初始化时检查用户登录状态
onMounted(() => {
  if (!userStore.userInfo?.id) {
    ElMessage.warning('请先登录')
    router.push('/login')
  }
})
</script>

<template>
  <div class="add-goods-container">
    <!-- 头部 -->
    <div class="header">
      <h2>上架新商品</h2>
      <el-button @click="cancel">返回</el-button>
    </div>

    <!-- 表单内容 -->
    <el-card class="form-card" shadow="hover">
      <el-form
        ref="formRef"
        :model="goodsForm"
        :rules="rules"
        label-width="100px"
        label-position="right"
        status-icon
      >
        <!-- 商品名称 -->
        <el-form-item label="商品名称" prop="goods_name">
          <el-input 
            v-model="goodsForm.goods_name" 
            placeholder="请输入商品名称"
            maxlength="50"
            show-word-limit
            clearable
          />
        </el-form-item>

        <!-- 商品价格 -->
        <el-form-item label="商品价格" prop="goods_price">
          <el-input 
            v-model="goodsForm.goods_price" 
            placeholder="请输入商品价格"
            maxlength="10"
            clearable
          >
            <template #prefix>¥</template>
          </el-input>
          <div class="price-tip">支持两位小数，如：99.99</div>
        </el-form-item>

        <!-- 商品图片 -->
        <el-form-item label="商品图片">
          <el-upload
            ref="uploadRef"
            v-model:file-list="fileList"
            action="#"
            :auto-upload="false"
            :on-change="handleImageChange"
            :on-remove="handleImageRemove"
            :before-upload="beforeImageUpload"
            list-type="picture-card"
            :limit="1"
            accept="image/png,image/jpeg,image/jpg,image/gif,image/webp"
          >
            <el-icon><Plus /></el-icon>
            <template #tip>
              <div class="upload-tip">
                支持 png、jpg、jpeg、gif、webp 格式，文件大小不超过 5MB
              </div>
            </template>
          </el-upload>
        </el-form-item>

        <!-- 商品介绍 -->
        <el-form-item label="商品介绍" prop="goods_intro">
          <el-input
            v-model="goodsForm.goods_intro"
            type="textarea"
            :rows="4"
            placeholder="请输入商品详细介绍（选填）"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>

        <!-- 用户ID（隐藏字段） -->
        <el-form-item prop="user_id" style="display: none">
          <el-input v-model="goodsForm.user_id" />
        </el-form-item>

        <!-- 按钮组 -->
        <el-form-item>
          <el-button 
            type="primary" 
            @click="submitForm" 
            :loading="submitting"
            size="large"
          >
            {{ submitting ? '提交中...' : '立即上架' }}
          </el-button>
          <el-button @click="resetForm" size="large">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 预览卡片 -->
    <el-card class="preview-card" shadow="hover" v-if="goodsForm.goods_name || imageUrl || goodsForm.goods_price">
      <template #header>
        <div class="preview-header">
          <span>预览</span>
        </div>
      </template>
      <div class="preview-content">
        <div class="preview-image" v-if="imageUrl">
          <img :src="imageUrl" alt="商品预览图">
        </div>
        <div class="preview-image" v-else>
          <div class="no-image">暂无图片</div>
        </div>
        <div class="preview-info">
          <h4>{{ goodsForm.goods_name || '商品名称' }}</h4>
          <p class="preview-price">¥{{ goodsForm.goods_price || '0.00' }}</p>
          <p class="preview-intro">{{ goodsForm.goods_intro || '暂无商品介绍' }}</p>
        </div>
      </div>
    </el-card>
  </div>
</template>

<style scoped>
.add-goods-container {
  max-width: 800px;
  margin: 20px auto;
  padding: 0 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header h2 {
  margin: 0;
  color: #303133;
}

.form-card {
  margin-bottom: 20px;
}

.upload-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}

.price-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}

.preview-card {
  margin-top: 20px;
}

.preview-header {
  font-weight: bold;
  color: #303133;
}

.preview-content {
  display: flex;
  gap: 20px;
}

.preview-image {
  width: 120px;
  height: 120px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f5f7fa;
}

.preview-image img {
  max-width: 100%;
  max-height: 100%;
  object-fit: cover;
}

.no-image {
  color: #909399;
  font-size: 14px;
}

.preview-info {
  flex: 1;
}

.preview-info h4 {
  margin: 0 0 10px 0;
  font-size: 16px;
  color: #303133;
}

.preview-price {
  font-size: 18px;
  color: #f56c6c;
  font-weight: bold;
  margin: 0 0 10px 0;
}

.preview-intro {
  font-size: 14px;
  color: #606266;
  margin: 0;
  line-height: 1.5;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .preview-content {
    flex-direction: column;
  }
  
  .preview-image {
    width: 100%;
    height: 200px;
  }
}
</style>