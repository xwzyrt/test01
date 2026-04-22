<template>
  <div class="admin-container">
    <!-- 头部 -->
    <div class="admin-header">
      <h2>👑 管理员后台 - 用户管理</h2>
      <div class="header-right">
        <el-button type="success" @click="showInviteDialog = true" size="small">
          <el-icon><Plus /></el-icon>
          邀请管理员
        </el-button>
        <span>欢迎，{{ adminName }}</span>
        <el-button type="danger" @click="logout" size="small">退出登录</el-button>
      </div>
    </div>

    <!-- 主要内容 -->
    <div class="admin-content">
      <!-- 搜索栏 -->
      <div class="search-bar">
        <el-input
          v-model="searchKeyword"
          placeholder="输入用户名搜索"
          clearable
          @clear="loadUserList"
          @keyup.enter="handleSearch"
          style="width: 300px"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button type="primary" @click="handleSearch">搜索</el-button>
        <el-button @click="resetSearch">重置</el-button>
        <el-button @click="loadUserList" :loading="loading">刷新</el-button>
      </div>

      <!-- 用户列表表格 -->
      <el-table 
        :data="paginatedUsers"  
        style="width: 100%" 
        v-loading="loading"
        border
      >
        <el-table-column prop="id" label="用户ID" width="80" />
        <el-table-column prop="username" label="用户名" width="150" />
        <el-table-column label="头像" width="80">
          <template #default="{ row }">
            <el-avatar 
              :src="getAvatarUrl(row.avatar)"
              :size="40"
            />
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.role === 3 ? 'danger' : 'success'" size="small">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="注册时间" width="180" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button 
              v-if="row.role !== 3"
              type="danger" 
              size="small"
              @click="handleBanUser(row)"
              :loading="banLoading[row.id]"
            >
              封禁
            </el-button>
            <el-button 
              v-else
              type="success" 
              size="small"
              @click="handleUnbanUser(row)"
              :loading="banLoading[row.id]"
            >
              解封
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="userList.length"
          layout="total, sizes, prev, pager, next"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </div>

    <!-- 邀请管理员对话框 -->
    <el-dialog
      v-model="showInviteDialog"
      title="邀请管理员"
      width="30%"
      :close-on-click-modal="false"
    >
      <el-form :model="adminForm" :rules="adminRules" ref="adminFormRef" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input 
            v-model="adminForm.username" 
            placeholder="请输入用户名（2-20个字符）"
            clearable
          />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input 
            v-model="adminForm.password" 
            type="password"
            placeholder="请输入密码（6-15个字符）"
            show-password
            clearable
          />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input 
            v-model="adminForm.confirmPassword" 
            type="password"
            placeholder="请再次输入密码"
            show-password
            clearable
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showInviteDialog = false">取消</el-button>
          <el-button type="primary" @click="handleRegisterAdmin" :loading="registerLoading">
            确认邀请
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/userStore'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import { getUserList, banUser, unbanUser, searchUsers, registerAdmin } from '@/api/admin'  // 移除 getAdminList

const router = useRouter()
const userStore = useUserStore()

// 获取后端基础URL
const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8899'

// 管理员名称
const adminName = computed(() => userStore.userInfo?.username || '管理员')

// 用户列表数据
const userList = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const banLoading = ref({})

// 分页
const currentPage = ref(1)
const pageSize = ref(10)

// 邀请管理员对话框
const showInviteDialog = ref(false)
const registerLoading = ref(false)
const adminFormRef = ref()
const adminForm = ref({
  username: '',
  password: '',
  confirmPassword: ''
})

// 表单验证规则
const adminRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 2, max: 20, message: '用户名长度在2-20个字符之间', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9\u4e00-\u9fa5]+$/, message: '用户名只能包含字母、数字和中文', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 15, message: '密码长度在6-15个字符之间', trigger: 'blur' },
    { pattern: /^\S{6,15}$/, message: '密码不能包含空格', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== adminForm.value.password) {
          callback(new Error('两次输入密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

// 分页后的数据
const paginatedUsers = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return userList.value.slice(start, end)
})

// 获取完整的头像URL
const getAvatarUrl = (avatarPath) => {
  if (!avatarPath) {
    return 'https://cube.elemecdn.com/0/88/03b28dbfc9c8a6b1d3c4f0f8d5e6a7b8.png'
  }
  
  if (avatarPath.startsWith('http://') || avatarPath.startsWith('https://')) {
    return avatarPath
  }
  
  if (avatarPath.startsWith('/')) {
    return `${baseURL}${avatarPath}`
  }
  
  return `${baseURL}/${avatarPath}`
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return '未知'
  const date = new Date(dateStr)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

// 加载用户列表
const loadUserList = async () => {
  loading.value = true
  try {
    const res = await getUserList()
    if (res.code === 1) {
      userList.value = res.data.map(user => ({
        ...user,
        create_time: formatDate(user.create_time),
        avatar: user.avatar || null
      }))
      currentPage.value = 1
      console.log('用户列表加载成功:', userList.value)
    } else {
      ElMessage.error(res.message || '获取用户列表失败')
    }
  } catch (error) {
    console.error('加载用户列表失败:', error)
    ElMessage.error('加载用户列表失败，请重试')
  } finally {
    loading.value = false
  }
}

// 搜索用户
const handleSearch = async () => {
  if (!searchKeyword.value.trim()) {
    loadUserList()
    return
  }
  
  loading.value = true
  try {
    const res = await searchUsers(searchKeyword.value)
    if (res.code === 1) {
      userList.value = res.data.map(user => ({
        ...user,
        create_time: formatDate(user.create_time),
        avatar: user.avatar || null
      }))
      currentPage.value = 1
      ElMessage.success(`找到 ${res.data.length} 个用户`)
    } else {
      ElMessage.error(res.message || '搜索失败')
    }
  } catch (error) {
    console.error('搜索失败:', error)
    ElMessage.error('搜索失败，请重试')
  } finally {
    loading.value = false
  }
}

// 重置搜索
const resetSearch = () => {
  searchKeyword.value = ''
  loadUserList()
}

// 注册管理员
const handleRegisterAdmin = async () => {
  try {
    await adminFormRef.value.validate()
    
    registerLoading.value = true
    
    const res = await registerAdmin(adminForm.value.username, adminForm.value.password)
    
    if (res.code === 1) {
      ElMessage.success(`成功邀请 ${adminForm.value.username} 成为管理员`)
      showInviteDialog.value = false
      adminForm.value = {
        username: '',
        password: '',
        confirmPassword: ''
      }
    } else {
      ElMessage.error(res.message || '邀请失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('邀请管理员失败:', error)
      ElMessage.error('邀请失败，请重试')
    }
  } finally {
    registerLoading.value = false
  }
}

// 封禁用户
const handleBanUser = async (user) => {
  try {
    await ElMessageBox.confirm(
      `确定要封禁用户 "${user.username}" 吗？\n封禁后该用户将无法登录系统。`,
      '封禁确认',
      {
        confirmButtonText: '确定封禁',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    banLoading.value[user.id] = true
    const res = await banUser(user.id)
    
    if (res.code === 1) {
      ElMessage.success(`已封禁用户 ${user.username}`)
      await loadUserList()
    } else {
      ElMessage.error(res.message || '封禁失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('封禁失败:', error)
      ElMessage.error('封禁失败，请重试')
    }
  } finally {
    banLoading.value[user.id] = false
  }
}

// 解封用户
const handleUnbanUser = async (user) => {
  try {
    await ElMessageBox.confirm(
      `确定要解封用户 "${user.username}" 吗？\n解封后该用户可以正常登录系统。`,
      '解封确认',
      {
        confirmButtonText: '确定解封',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    
    banLoading.value[user.id] = true
    const res = await unbanUser(user.id)
    
    if (res.code === 1) {
      ElMessage.success(`已解封用户 ${user.username}`)
      await loadUserList()
    } else {
      ElMessage.error(res.message || '解封失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('解封失败:', error)
      ElMessage.error('解封失败，请重试')
    }
  } finally {
    banLoading.value[user.id] = false
  }
}

// 分页相关
const handleSizeChange = (val) => {
  pageSize.value = val
  currentPage.value = 1
}

const handleCurrentChange = (val) => {
  currentPage.value = val
}

// 退出登录
const logout = () => {
  ElMessageBox.confirm('确定要退出登录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    userStore.clearUserInfo()
    ElMessage.success('已退出登录')
    router.push('/login')
  }).catch(() => {})
}

// 组件挂载时加载数据
onMounted(() => {
  loadUserList()
})
</script>

<style scoped>
.admin-container {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.admin-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 20px 30px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.admin-header h2 {
  margin: 0;
  font-size: 20px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.admin-content {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.search-bar {
  margin-bottom: 20px;
  display: flex;
  gap: 10px;
  align-items: center;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

:deep(.el-table) {
  border-radius: 8px;
  overflow: hidden;
}

:deep(.el-table th) {
  background-color: #f5f7fa;
  color: #606266;
  font-weight: 600;
}

:deep(.el-avatar) {
  border: 1px solid #e4e7ed;
}
</style>