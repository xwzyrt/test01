<template>
  <div class="common-layout">
    <el-container class="container" style="height: 100vh;">
      <el-header>
        <div class="header-content">
          <!-- 左侧搜索框 -->
          <div class="search-section">
            <el-input
              v-model="searchKeyword"
              placeholder="搜索商品名称或描述..."
              class="search-input"
              @keyup.enter="handleSearch"
              clearable
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
              <template #append>
                <el-button @click="handleSearch" :disabled="!searchKeyword.trim()">
                  搜索
                </el-button>
              </template>
            </el-input>
            
            <!-- 搜索结果标签 -->
            <el-tag
              v-if="showSearchResults"
              type="info"
              closable
              @close="clearSearch"
              class="search-tag"
            >
              搜索：{{ searchKeyword }}
            </el-tag>
          </div>
          
          <!-- 右侧用户信息 -->
          <div class="user-section">
            <el-dropdown @command="handleCommand">
              <div class="avatar-wrapper">
                <el-avatar :size="32" :src="avatarUrl" />
                <span class="username">{{ username }}</span>
              </div>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">个人空间</el-dropdown-item>
                  <el-dropdown-item @click="handleLogout" command="logout" divided>退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
            
            <!--购物车消息数-->
            <el-badge :value="cartCount" :hidden="cartCount === 0" class="cart-badge">
              <el-icon class="cart-icon" @click="goToCart">
                <ShoppingCart />
              </el-icon>
            </el-badge>
          </div>
        </div>
      </el-header>
      
      <!--主要内容区-->
      <el-main>
        <!-- 根据状态显示不同内容 -->
        <SearchGoods 
          v-if="showSearchResults"
          ref="searchGoodsRef"
          :initial-keyword="searchKeyword"
          @back-to-home="clearSearch"
        />
        
        <!--商品展示页-->
        <HomeJia 
          v-else
          @add-to-cart="fetchCartCount" 
        />
      </el-main>

      <!--底部组件-->
      <el-footer>
        <DiBuZuiJia />
      </el-footer>
    </el-container>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ShoppingCart, Search } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'  
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/reques'
import { useUserStore } from '@/stores/userStore'

// 导入子组件
import DiBuZuiJia from './users/DiBuZuiJian.vue'
import HomeJia from './users/HomeJia.vue'
import SearchGoods from './goods/SearchGoods.vue'

// 导入图片
import avatarImage from '@/image/史迪仔玩偶.jpg'

const router = useRouter()
const userStore = useUserStore()

// 购物车商品数量
const cartCount = ref(0)
const forceUpdate = ref(0)

// 搜索相关
const searchKeyword = ref('')
const showSearchResults = ref(false)
const searchGoodsRef = ref(null)

// 头像URL
const avatarUrl = computed(() => {
  forceUpdate.value
  const userAvatar = userStore.userInfo?.url
  console.log('当前头像URL:', userAvatar)
  
  if (userAvatar && userAvatar !== 'None' && userAvatar !== 'null') {
    if (userAvatar.startsWith('/images/')) {
      return `http://127.0.0.1:8899${userAvatar}`
    }
    return userAvatar
  }
  return avatarImage
})

// 用户名
const username = computed(() => userStore.userInfo?.username || '用户')

// 检查是否登录
const isLoggedIn = computed(() => !!userStore.token)

// 获取购物车数量
const fetchCartCount = async () => {
  if (!isLoggedIn.value || !userStore.userInfo?.id) {
    cartCount.value = 0
    return
  }

  try {
    const response = await request({
      url: `/cart/list/${userStore.userInfo.id}`,
      method: 'get'
    })

    if (response.code === 1) {
      cartCount.value = response.data?.length || 0
    } else {
      cartCount.value = 0
    }
  } catch (error) {
    console.error('获取购物车数量失败:', error)
    cartCount.value = 0
  }
}

// 跳转到购物车
const goToCart = () => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }
  router.push('/user/shoppingcar')
}

// 退出登录
const handleLogout = () => {
  ElMessageBox.confirm('确定要退出登录吗？', '退出登录', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    userStore.clearUserInfo()
    cartCount.value = 0
    ElMessage.success('已退出登录')
    router.push('/')
  }).catch(() => {})
}

// 头像下拉菜单
const handleCommand = (command) => {
  switch(command) {
    case 'profile':
      router.push('/user')
      break
    case 'switch':
      console.log('切换账号')
      break
  }
}

// 处理搜索
const handleSearch = () => {
  if (!searchKeyword.value.trim()) {
    ElMessage.warning('请输入搜索关键词')
    return
  }
  showSearchResults.value = true
  if (searchGoodsRef.value) {
    searchGoodsRef.value.handleExternalSearch(searchKeyword.value)
  }
}

// 清除搜索
const clearSearch = () => {
  searchKeyword.value = ''
  showSearchResults.value = false
  if (searchGoodsRef.value) {
    searchGoodsRef.value.clearSearch()
  }
}

onMounted(() => {
  if (isLoggedIn.value) {
    fetchCartCount()
  }
})
</script>

<style scoped>
.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  gap: 20px;
}

.search-section {
  flex: 1;
  max-width: 500px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.search-input {
  flex: 1;
}

.search-input :deep(.el-input__wrapper) {
  border-radius: 18px 0 0 18px;
}

.search-input :deep(.el-input-group__append) {
  border-radius: 0 18px 18px 0;
  padding: 0;
}

.user-section {
  display: flex;
  align-items: center;
  gap: 20px;
}

.avatar-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.username {
  font-size: 14px;
  color: #333;
}

.cart-icon {
  font-size: 20px;
  cursor: pointer;
  transition: all 0.3s;
}

.cart-icon:hover {
  color: var(--el-color-primary);
  transform: scale(1.1);
}

.cart-badge :deep(.el-badge__content) {
  background-color: #f56c6c;
}

.el-header {
  background-color: #fff;
  border-bottom: 1px solid #eee;
  line-height: 60px;
  padding: 0 20px;
  position: sticky;
  top: 0;
  z-index: 100;
}

.el-main {
  background-color: #f5f5f5;
  padding: 20px;
  overflow-y: auto;
}

.el-footer {
  background-color: #fff;
  text-align: center;
  line-height: 60px;
  border-top: 1px solid #eee;
}

@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
  }
  
  .search-section {
    max-width: 100%;
    flex-wrap: wrap;
  }
}
</style>