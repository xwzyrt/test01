<template>
  <div class="address-container">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>收货地址管理</h2>
      <el-button type="primary" @click="openAddDialog">
        <el-icon><Plus /></el-icon>新增地址
      </el-button>
    </div>

    <!-- 地址列表 -->
    <div class="address-list" v-loading="loading">
      <el-empty v-if="addressList.length === 0" description="暂无收货地址，点击右上角添加" />
      
      <el-card v-for="item in addressList" :key="item.id" class="address-card" shadow="hover">
        <div class="address-content">
          <div class="address-info">
            <div class="address-text">
              <span class="label">收货地址：</span>
              <span class="value">{{ item.address }}</span>
            </div>
            <div class="address-time">
              <span class="label">添加时间：</span>
              <span class="value">{{ formatDate(item.ctime) }}</span>
            </div>
          </div>
          
          <div class="address-actions">
            <el-button type="primary" link @click="openEditDialog(item)">
              <el-icon><Edit /></el-icon>编辑
            </el-button>
            <el-button type="danger" link @click="handleDelete(item.id)">
              <el-icon><Delete /></el-icon>删除
            </el-button>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 添加/编辑地址对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogType === 'add' ? '新增收货地址' : '编辑收货地址'"
      width="500px"
      destroy-on-close
    >
      <el-form 
        ref="formRef"
        :model="addressForm"
        :rules="formRules"
        label-width="80px"
      >
        <el-form-item label="收货地址" prop="address">
          <el-input
            v-model="addressForm.address"
            type="textarea"
            :rows="3"
            placeholder="请输入详细收货地址"
            maxlength="255"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitForm" :loading="submitting">
            确定
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Edit, Delete } from '@element-plus/icons-vue'
import request from '@/utils/reques'
import { useUserStore } from '@/stores/userStore'

const userStore = useUserStore()
const loading = ref(false)
const addressList = ref([])
const dialogVisible = ref(false)
const dialogType = ref('add')
const submitting = ref(false)
const currentAddressId = ref(null)
const formRef = ref(null)

// 地址表单
const addressForm = reactive({
  address: ''
})

// 表单验证规则
const formRules = {
  address: [
    { required: true, message: '请输入收货地址', trigger: 'blur' },
    { min: 5, message: '地址至少5个字符', trigger: 'blur' },
    { max: 255, message: '地址不能超过255个字符', trigger: 'blur' }
  ]
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return '未知'
  const date = new Date(dateStr)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hour = String(date.getHours()).padStart(2, '0')
  const minute = String(date.getMinutes()).padStart(2, '0')
  return `${year}-${month}-${day} ${hour}:${minute}`
}

// 获取地址列表
const getAddressList = async () => {
  const userId = userStore.userInfo?.id
  if (!userId) {
    ElMessage.warning('请先登录')
    return
  }

  loading.value = true
  try {
    const response = await request({
      url: `/address/list/${userId}`,
      method: 'get'
    })

    if (response.code === 1) {
      addressList.value = response.data
    } else {
      ElMessage.error(response.message || '获取地址列表失败')
    }
  } catch (error) {
    console.error('获取地址列表失败:', error)
    ElMessage.error('获取地址列表失败')
  } finally {
    loading.value = false
  }
}

// 打开添加对话框
const openAddDialog = () => {
  dialogType.value = 'add'
  addressForm.address = ''
  currentAddressId.value = null
  dialogVisible.value = true
  // 重置表单验证
  nextTick(() => {
    formRef.value?.clearValidate()
  })
}

// 打开编辑对话框
const openEditDialog = (item) => {
  dialogType.value = 'edit'
  addressForm.address = item.address
  currentAddressId.value = item.id
  dialogVisible.value = true
  // 重置表单验证
  nextTick(() => {
    formRef.value?.clearValidate()
  })
}

// 提交表单
const submitForm = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return

    const userId = userStore.userInfo?.id
    if (!userId) {
      ElMessage.warning('请先登录')
      return
    }

    submitting.value = true
    try {
      let response
      
      if (dialogType.value === 'add') {
        // 添加地址
        response = await request({
          url: '/address/add',
          method: 'post',
          data: {
            user_id: userId,
            address: addressForm.address
          }
        })
      } else {
        // 更新地址
        response = await request({
          url: `/address/update/${currentAddressId.value}`,
          method: 'put',
          data: {
            address: addressForm.address
          }
        })
      }

      if (response.code === 1) {
        ElMessage.success(dialogType.value === 'add' ? '添加成功' : '更新成功')
        dialogVisible.value = false
        await getAddressList() // 刷新列表
      } else {
        ElMessage.error(response.message || '操作失败')
      }
    } catch (error) {
      console.error('操作失败:', error)
      ElMessage.error('操作失败')
    } finally {
      submitting.value = false
    }
  })
}

// 删除地址
const handleDelete = (addressId) => {
  ElMessageBox.confirm('确定要删除这个收货地址吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      const response = await request({
        url: `/address/delete/${addressId}`,
        method: 'delete'
      })

      if (response.code === 1) {
        ElMessage.success('删除成功')
        await getAddressList() // 刷新列表
      } else {
        ElMessage.error(response.message || '删除失败')
      }
    } catch (error) {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

// 页面加载时获取地址列表
onMounted(() => {
  getAddressList()
})
</script>

<style scoped>
.address-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h2 {
  margin: 0;
  font-size: 20px;
  color: #303133;
}

.address-list {
  min-height: 300px;
}

.address-card {
  margin-bottom: 16px;
  transition: all 0.3s;
}

.address-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.address-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.address-info {
  flex: 1;
}

.address-text {
  margin-bottom: 8px;
  font-size: 15px;
  line-height: 1.6;
}

.address-time {
  font-size: 13px;
  color: #909399;
}

.label {
  color: #606266;
  font-weight: 400;
}

.value {
  color: #303133;
}

.address-actions {
  display: flex;
  gap: 12px;
  margin-left: 20px;
}

.address-actions .el-button {
  font-size: 13px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .address-container {
    padding: 10px;
  }

  .page-header {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }

  .address-content {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .address-actions {
    margin-left: 0;
    width: 100%;
    justify-content: flex-end;
  }
}

/* 对话框样式 */
:deep(.el-dialog) {
  border-radius: 8px;
}

:deep(.el-dialog__header) {
  margin-right: 0;
  padding: 20px 20px 10px;
  border-bottom: 1px solid #e4e7ed;
}

:deep(.el-dialog__title) {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

:deep(.el-dialog__body) {
  padding: 20px;
}

:deep(.el-dialog__footer) {
  padding: 10px 20px 20px;
  border-top: 1px solid #e4e7ed;
}

/* 表单样式 */
:deep(.el-form-item__label) {
  font-weight: 500;
  color: #606266;
}

:deep(.el-textarea__inner) {
  font-family: inherit;
  resize: vertical;
  min-height: 80px;
}

/* 空状态样式 */
:deep(.el-empty) {
  padding: 40px 0;
}

:deep(.el-empty__description) {
  margin-top: 16px;
  color: #909399;
}
</style>