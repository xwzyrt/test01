<template>
  <div class="bottom-nav">
    <el-menu
      :default-active="activeIndex"
      mode="horizontal"
      :ellipsis="false"
      class="nav-menu"
      @select="handleSelect"
    >
      <el-menu-item index="profile">
        <el-icon><User /></el-icon>
        <span>我的</span>
      </el-menu-item>
      
      <el-menu-item index="products">
        <el-icon><Shop /></el-icon>
        <span>发布</span>
      </el-menu-item>
      
      <el-menu-item index="orders">
        <el-icon><List /></el-icon>
        <span>订单</span>
      </el-menu-item>
    </el-menu>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { User, Shop, List } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()

// 计算当前激活的菜单项
const activeIndex = computed(() => {
  const path = route.path
  switch(path) {
    case '/user':
      return 'profile'
    case '/user/products':
      return 'products'
    case '/user/orders':
      return 'orders'
    default:
      return 'profile'
  }
})

// 处理菜单选择
const handleSelect = (index) => {
  switch(index) {
    case 'profile':
      router.push('/user')
      break
    case 'products':
      router.push('/user/products')
      break
    case 'orders':
      router.push('/user/orders')
      break
  }
}
</script>

<style scoped>
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: rgba(255, 255, 255, 0.98);
  backdrop-filter: blur(10px);
  border-top: 1px solid rgba(0, 0, 0, 0.08);
  box-shadow: 0 -2px 8px rgba(0, 0, 0, 0.05);
  z-index: 1000;
}

.nav-menu {
  display: flex;
  justify-content: space-around;
  align-items: center;
  max-width: 500px;
  margin: 0 auto;
  background: transparent;
  border-bottom: none;
  padding: 4px 16px;
  padding-bottom: max(4px, env(safe-area-inset-bottom));
}

:deep(.el-menu-item) {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 3px;
  height: auto;
  padding: 4px 8px;
  border-radius: 8px;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  color: #8e8e93;
  background: transparent;
  flex: 1;
  min-width: 0;
}

:deep(.el-menu-item:hover) {
  background: rgba(0, 122, 255, 0.06);
  transform: translateY(-1px);
}

:deep(.el-menu-item.is-active) {
  color: #007aff;
  background: transparent;
  border-bottom: none;
}

:deep(.el-menu-item.is-active) .el-icon {
  transform: scale(1.05);
}

:deep(.el-menu-item.is-active)::after {
  content: '';
  position: absolute;
  bottom: 2px;
  left: 50%;
  transform: translateX(-50%);
  width: 16px;
  height: 2px;
  background: #007aff;
  border-radius: 2px;
  animation: slideIn 0.2s ease;
}

:deep(.el-icon) {
  font-size: 20px;
  transition: transform 0.2s ease;
  margin-right: 0;
}

:deep(.el-menu-item span) {
  font-size: 10px;
  font-weight: 500;
  letter-spacing: 0.2px;
  margin-left: 0;
  line-height: 1.2;
}

@keyframes slideIn {
  from {
    width: 0;
    opacity: 0;
  }
  to {
    width: 16px;
    opacity: 1;
  }
}

/* 响应式调整 */
@media (max-width: 480px) {
  .nav-menu {
    padding: 3px 12px;
    padding-bottom: max(3px, env(safe-area-inset-bottom));
  }
  
  :deep(.el-icon) {
    font-size: 18px;
  }
  
  :deep(.el-menu-item span) {
    font-size: 9px;
  }
  
  :deep(.el-menu-item) {
    padding: 3px 6px;
    gap: 2px;
  }
}

/* 暗色模式支持 */
@media (prefers-color-scheme: dark) {
  .bottom-nav {
    background: rgba(28, 28, 30, 0.98);
    border-top-color: rgba(255, 255, 255, 0.08);
  }
  
  :deep(.el-menu-item) {
    color: #8e8e93;
  }
  
  :deep(.el-menu-item.is-active) {
    color: #0a84ff;
  }
  
  :deep(.el-menu-item.is-active)::after {
    background: #0a84ff;
  }
  
  :deep(.el-menu-item:hover) {
    background: rgba(10, 132, 255, 0.08);
  }
}

/* 移除点击时的默认高亮 */
:deep(.el-menu-item) {
  -webkit-tap-highlight-color: transparent;
  user-select: none;
}

/* 优化点击反馈 */
:deep(.el-menu-item:active) {
  transform: scale(0.97);
}
</style>