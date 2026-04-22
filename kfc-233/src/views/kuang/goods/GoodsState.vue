<template>
  <div class="seller-orders-container">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>我的订单</h2>
      <div class="header-tabs">
        <el-radio-group v-model="orderStatus" size="large" @change="handleStatusChange">
          <el-radio-button label="all">全部订单</el-radio-button>
          <el-radio-button label="pending">待发货</el-radio-button>
          <el-radio-button label="shipped">已发货</el-radio-button>
        </el-radio-group>
      </div>
    </div>

    <!-- 订单列表 -->
    <div class="order-list" v-loading="loading">
      <!-- 无订单提示 -->
      <el-empty v-if="filteredOrders.length === 0" :description="emptyDescription" />
      
      <!-- 订单卡片 -->
      <el-card v-for="item in filteredOrders" :key="item.order_id" class="order-card" shadow="hover">
        <!-- 订单头部 -->
        <div class="order-header">
          <div class="order-info">
            <span class="order-time">下单时间：{{ formatDate(item.order_time) }}</span>
            <span class="order-id">订单号：{{ item.order_id }}</span>
          </div>
          <div class="order-state">
            <el-tag :type="item.order_state === 0 ? 'warning' : 'success'">
              {{ item.order_state === 0 ? '待发货' : '已发货' }}
            </el-tag>
          </div>
        </div>

        <!-- 商品信息 -->
        <div class="goods-info" @click="goToGoodsDetail(item.goods.id)">
          <div class="goods-image">
            <el-image
              :src="getImageUrl(item.goods.url)"
              fit="cover"
              class="goods-img"
            >
              <template #error>
                <div class="image-error">
                  <el-icon><Picture /></el-icon>
                </div>
              </template>
            </el-image>
          </div>
          
          <div class="goods-detail">
            <div class="goods-name">{{ item.goods.name }}</div>
            <div class="goods-price">¥ {{ formatPrice(item.goods.price) }}</div>
            <div class="goods-intro">{{ item.goods.intro || '暂无商品描述' }}</div>
          </div>
        </div>

        <!-- 客户信息 -->
        <div class="customer-info" v-if="item.buyer">
          <div class="info-title">
            <el-icon><User /></el-icon>
            <span>客户信息</span>
          </div>
          <div class="info-content">
            <div class="customer-avatar">
              <el-avatar :size="48" :src="getImageUrl(item.buyer.avatar)">
                {{ item.buyer.name?.charAt(0) || '客' }}
              </el-avatar>
            </div>
            <div class="customer-detail">
              <div class="customer-name">
                <span class="label">客户姓名：</span>
                <span class="value">{{ item.buyer.name || '未知' }}</span>
              </div>
              <div class="customer-id">
                <span class="label">客户ID：</span>
                <span class="value">{{ item.buyer.id }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 收货地址 -->
        <div class="address-info">
          <div class="info-title">
            <el-icon><Location /></el-icon>
            <span>收货信息</span>
          </div>
          <div class="address-content">
            <div class="address-text">{{ item.order_address }}</div>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="order-actions">
          <template v-if="item.order_state === 0">
            <el-button 
              type="primary" 
              size="large"
              @click="handleShip(item)"
              :loading="shippingId === item.order_id"
            >
              立即发货
            </el-button>
            <el-button 
              type="info" 
              size="large"
              @click="contactBuyer(item.buyer)"
            >
              联系买家
            </el-button>
          </template>
          <template v-else>
            <el-button 
              type="success" 
              size="large"
              disabled
            >
              已发货
            </el-button>
            <el-button 
              type="info" 
              size="large"
              @click="contactBuyer(item.buyer)"
            >
              联系买家
            </el-button>
          </template>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Picture, User, Location } from '@element-plus/icons-vue'
import request from '@/utils/reques'
import { useUserStore } from '@/stores/userStore'

const router = useRouter()
const userStore = useUserStore()

// 初始化用户信息
userStore.initUserInfo?.()

const imageBaseUrl = 'http://127.0.0.1:8899'
const loading = ref(false)
const allOrders = ref([])
const orderStatus = ref('all')
const shippingId = ref(null)

// 获取当前用户ID
const currentUserId = computed(() => userStore.userInfo?.id)

// 根据状态筛选订单
const filteredOrders = computed(() => {
  if (orderStatus.value === 'all') {
    return allOrders.value
  }
  const state = orderStatus.value === 'pending' ? 0 : 1
  return allOrders.value.filter(item => item.order_state === state)
})

// 空状态描述
const emptyDescription = computed(() => {
  if (orderStatus.value === 'all') {
    return '暂无订单'
  } else if (orderStatus.value === 'pending') {
    return '暂无待发货订单'
  } else {
    return '暂无已发货订单'
  }
})

// 获取完整图片URL
const getImageUrl = (url) => {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return `${imageBaseUrl}${url}`
}

// 格式化价格
const formatPrice = (price) => {
  return Number(price).toFixed(2)
}

// 格式化时间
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

// 获取卖家订单列表
const getSellerOrders = async () => {
  if (!currentUserId.value) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }

  loading.value = true
  try {
    const response = await request({
      url: `/order/seller/${currentUserId.value}`,
      method: 'get'
    })

    if (response.code === 1) {
      allOrders.value = response.data
      console.log('卖家订单列表:', allOrders.value)
    } else {
      ElMessage.error(response.message || '获取订单列表失败')
    }
  } catch (error) {
    console.error('获取订单列表失败:', error)
    ElMessage.error('获取订单列表失败')
  } finally {
    loading.value = false
  }
}

// 切换订单状态
const handleStatusChange = (val) => {
  console.log('切换到:', val)
}

// 发货
const handleShip = async (order) => {
  try {
    await ElMessageBox.confirm(
      `确认给买家「${order.buyer?.name || '未知'}」发货吗？`, 
      '发货确认', 
      {
        confirmButtonText: '确认发货',
        cancelButtonText: '取消',
        type: 'info'
      }
    )

    shippingId.value = order.order_id
    const response = await request({
      url: `/order/update/${order.order_id}`,
      method: 'put',
      data: {
        order_state: 1
      }
    })

    if (response.code === 1) {
      ElMessage.success('发货成功！')
      // 刷新列表
      await getSellerOrders()
    } else {
      ElMessage.error(response.message || '发货失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('发货失败:', error)
      ElMessage.error('发货失败：' + (error.message || '未知错误'))
    }
  } finally {
    shippingId.value = null
  }
}

// 联系买家
const contactBuyer = (buyer) => {
  ElMessage.info(`功能开发中...\n买家：${buyer?.name || '未知'}`)
}

// 跳转到商品详情
const goToGoodsDetail = (goodsId) => {
  router.push(`/goodsxingxi?id=${goodsId}`)
}

// 页面加载时获取订单
onMounted(() => {
  getSellerOrders()
})
</script>

<style scoped>
.seller-orders-container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
  min-height: calc(100vh - 120px);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h2 {
  margin: 0;
  font-size: 24px;
  color: #303133;
}

.order-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.order-card {
  transition: all 0.3s;
  border-radius: 8px;
}

.order-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 12px;
  border-bottom: 1px solid #e4e7ed;
  margin-bottom: 12px;
}

.order-info {
  display: flex;
  gap: 20px;
  font-size: 13px;
  color: #909399;
}

.goods-info {
  display: flex;
  gap: 16px;
  margin-bottom: 16px;
  cursor: pointer;
}

.goods-image {
  width: 100px;
  height: 100px;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  overflow: hidden;
  flex-shrink: 0;
}

.goods-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.image-error {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f5f7fa;
  color: #909399;
}

.goods-detail {
  flex: 1;
}

.goods-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.goods-price {
  font-size: 18px;
  font-weight: bold;
  color: #f56c6c;
  margin-bottom: 8px;
}

.goods-intro {
  font-size: 13px;
  color: #606266;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  box-orient: vertical;
  overflow: hidden;
}

/* 客户信息 */
.customer-info {
  background-color: #f5f7fa;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 16px;
}

.info-title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

.info-title .el-icon {
  font-size: 16px;
  color: #409eff;
}

.info-content {
  display: flex;
  gap: 16px;
}

.customer-avatar {
  flex-shrink: 0;
}

.customer-detail {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.customer-name,
.customer-id {
  display: flex;
  align-items: center;
}

.label {
  width: 70px;
  font-size: 14px;
  color: #909399;
}

.value {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
}

/* 收货地址 */
.address-info {
  background-color: #fef0f0;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 16px;
}

.address-content {
  padding-left: 24px;
}

.address-text {
  font-size: 14px;
  color: #303133;
  line-height: 1.6;
  background-color: white;
  padding: 12px;
  border-radius: 4px;
  border: 1px solid #f56c6c20;
}

/* 操作按钮 */
.order-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

.order-actions .el-button {
  min-width: 100px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .seller-orders-container {
    padding: 10px;
  }

  .page-header {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }

  .order-info {
    flex-direction: column;
    gap: 4px;
  }

  .goods-info {
    flex-direction: column;
  }

  .goods-image {
    width: 100%;
    height: 160px;
  }

  .info-content {
    flex-direction: column;
    align-items: center;
    text-align: center;
  }

  .customer-name,
  .customer-id {
    justify-content: center;
  }

  .address-content {
    padding-left: 0;
  }

  .order-actions {
    flex-direction: column;
  }

  .order-actions .el-button {
    width: 100%;
  }
}
</style>