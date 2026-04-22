<script setup>
//个人空间
import { User, Goods, ShoppingCartFull, Discount, Edit, 
         Setting, Collection, ChatDotRound, 
         ArrowRight, ArrowLeft, ShoppingBag } from '@element-plus/icons-vue'
import { ref, computed } from 'vue'
import { useUserStore } from '@/stores/userStore'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage,ElMessageBox} from 'element-plus'

const userStore = useUserStore()
const router = useRouter()
const route = useRoute()

// 侧边栏折叠状态
const isCollapse = ref(false)

// 当前用户信息
const userInfo = computed(() => userStore.userInfo || {})

// 处理侧边栏折叠
const handleCollapse = () => {
  isCollapse.value = !isCollapse.value
}

// 菜单列表
const menuItems = [
  {
    index: '1',
    title: '用户信息',
    icon: User,
    children: [
      { path: '/user/name', title: '用户名', icon: Edit },
      { path: '/user/password', title: '用户密码', icon: Setting },
      { path: '/user/avatar', title: '用户头像', icon: Collection }
    ]
  },
  {
    index: '2',
    title: '我的商品',
    icon: Goods,
    children: [
      { path: '/user/products', title: '发布的商品', icon: Goods },
      { path: '/user/orders', title: '我的订单', icon: ChatDotRound }
    ]
  },
  {
    index: '3',
    title: '我的购物车',
    icon: ShoppingCartFull,
    path: '/user/shoppingcar'
  },
  {
    index: '4',
    title: '我的地址',
    icon: Discount,
    path: '/user/address'
  },
  {
    index: '4',
    title: '待发的商品',
    icon: ShoppingBag,
    path: '/user/state'
  }
]


// 退出登录函数
const handleLogout = () => {
  // 弹出确认框，让用户确认是否退出登录
  ElMessageBox.confirm('确定要退出登录吗？', '退出登录', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    // 用户确认退出
    // 1. 清除用户信息
    userStore.clearUserInfo()
    
    // 2. 显示退出成功提示
    ElMessage({
      type: 'success',
      message: '已退出登录'
    })
    
    // 3. 跳转到登录页
    router.push('/')
  }).catch(() => {
    // 用户取消退出，不做任何操作
    console.log('取消退出登录')
  })
}

</script>

<template>
  <div class="personal-center">
    <!-- 顶部导航栏 -->
    <div class="header">
      <div class="header-left">
        <el-button 
          :icon="isCollapse ? ArrowRight : ArrowLeft" 
          @click="handleCollapse"
          text
          size="small"
        />
        <span class="page-title">个人中心</span>
      </div>
      <div class="header-right">
        <el-dropdown>
          <div class="user-info">
            <el-avatar 
              :size="32" 
              :src="userInfo.url || 'https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png'"
            >
              <el-icon><User /></el-icon>
            </el-avatar>
            <span class="username">{{ userInfo.username || '用户' }}</span>
          </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="router.push('/user/name')">
                <el-icon><Edit /></el-icon>修改资料
              </el-dropdown-item>
              <el-dropdown-item @click="handleLogout" divided>退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <div class="main-container">
      <!-- 侧边栏 -->
      <el-aside :width="isCollapse ? '64px' : '240px'" class="aside">
        <el-scrollbar>
          <el-menu
            :default-active="route.path"
            :collapse="isCollapse"
            :collapse-transition="false"
            router
            class="custom-menu"
          >
            <!-- 用户信息卡片 -->
            <div v-if="!isCollapse" class="user-profile-card">
              <div class="profile-content">
                <el-avatar 
                  :size="60" 
                  :src="userInfo.url"
                  class="profile-avatar"
                >
                  {{ userInfo.username?.charAt(0) || '用' }}
                </el-avatar>
                <div class="profile-info">
                  <h3>{{ userInfo.username || '用户' }}</h3>
                  <p>ID: {{ userInfo.id || '******' }}</p>
                </div>
              </div>
            </div>

            <!-- 菜单项 -->
            <template v-for="item in menuItems" :key="item.index">
              <!-- 有子菜单 -->
              <el-sub-menu v-if="item.children" :index="item.index">
                <template #title>
                  <el-icon><component :is="item.icon" /></el-icon>
                  <span>{{ item.title }}</span>
                </template>
                <el-menu-item 
                  v-for="child in item.children" 
                  :key="child.path"
                  :index="child.path"
                >
                  <el-icon><component :is="child.icon" /></el-icon>
                  <span>{{ child.title }}</span>
                </el-menu-item>
              </el-sub-menu>

              <!-- 无子菜单 -->
              <el-menu-item v-else :index="item.path">
                <el-icon><component :is="item.icon" /></el-icon>
                <span>{{ item.title }}</span>
              </el-menu-item>
            </template>
          </el-menu>
        </el-scrollbar>
      </el-aside>

      <!-- 内容区域 -->
      <el-main class="content">
        <div class="content-wrapper">
          <!-- 面包屑导航 -->
          <div class="breadcrumb">
            <el-breadcrumb separator="/">
              <el-breadcrumb-item :to="{ path: '/zhuye' }">首页</el-breadcrumb-item>
              <el-breadcrumb-item>个人中心</el-breadcrumb-item>
              <el-breadcrumb-item>{{ route.meta?.title || '详情' }}</el-breadcrumb-item>
            </el-breadcrumb>
          </div>

          <!-- 主要内容卡片 -->
          <el-card class="content-card" shadow="hover">
            <router-view v-slot="{ Component }">
              <transition name="fade" mode="out-in">
                <component :is="Component" />
              </transition>
            </router-view>
          </el-card>
        </div>
      </el-main>
    </div>
  </div>
</template>

<style scoped>
.personal-center {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: #f5f7fa;
  overflow: hidden;
}

/* 头部样式 */
.header {
  height: 60px;
  background: white;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  z-index: 10;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.page-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.header-right {
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 5px 10px;
  border-radius: 20px;
  transition: all 0.3s;
}

.user-info:hover {
  background-color: #f5f7fa;
}

.username {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
}

/* 主要内容区域 */
.main-container {
  flex: 1;
  display: flex;
  overflow: hidden;
}

/* 侧边栏样式 */
.aside {
  background: white;
  border-right: 1px solid #e4e7ed;
  transition: width 0.3s;
  overflow-x: hidden;
  box-shadow: 2px 0 8px rgba(0, 21, 41, 0.05);
}

.custom-menu {
  border-right: none;
}

/* 用户资料卡片 */
.user-profile-card {
  padding: 20px 16px;
  border-bottom: 1px solid #e4e7ed;
  margin-bottom: 8px;
}

.profile-content {
  display: flex;
  align-items: center;
  gap: 12px;
}

.profile-avatar {
  border: 2px solid #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.2);
  transition: transform 0.3s;
}

.profile-avatar:hover {
  transform: scale(1.05);
}

.profile-info {
  flex: 1;
}

.profile-info h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.profile-info p {
  margin: 4px 0 0;
  font-size: 12px;
  color: #909399;
}

/* 菜单样式 */
:deep(.el-menu) {
  background: transparent;
}

:deep(.el-menu-item) {
  border-radius: 8px;
  margin: 4px 8px;
  width: calc(100% - 16px);
  transition: all 0.3s;
}

:deep(.el-menu-item.is-active) {
  background: linear-gradient(90deg, #ecf5ff, #d9ecff);
  color: #409eff;
  font-weight: 500;
}

:deep(.el-menu-item:hover) {
  background-color: #f5f7fa;
  transform: translateX(4px);
}

:deep(.el-sub-menu__title) {
  border-radius: 8px;
  margin: 4px 8px;
  width: calc(100% - 16px);
}

:deep(.el-menu--collapse .el-menu-item) {
  margin: 4px auto;
  width: 40px;
  display: flex;
  justify-content: center;
}

/* 内容区域样式 */
.content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background-color: #f5f7fa;
}

.content-wrapper {
  max-width: 1200px;
  margin: 0 auto;
}

.breadcrumb {
  margin-bottom: 20px;
  padding: 0 4px;
}

.content-card {
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s;
}

.content-card:hover {
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
}

/* 页面切换动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* 滚动条美化 */
.el-scrollbar {
  height: 100%;
}

.el-scrollbar__wrap {
  overflow-x: hidden;
}

::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-thumb {
  background: #c0c4cc;
  border-radius: 3px;
}

::-webkit-scrollbar-track {
  background: #f5f7fa;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .aside {
    position: fixed;
    left: 0;
    top: 60px;
    bottom: 0;
    z-index: 100;
  }
  
  .header-left {
    gap: 8px;
  }
  
  .username {
    display: none;
  }
  
  .content {
    padding: 12px;
  }
}

/* 动画效果 */
@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateX(-20px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.content-card {
  animation: slideIn 0.5s ease;
}
</style>