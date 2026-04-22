<template>
  <div class="my-orders-container">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>我的订单</h2>
      <div class="header-tabs">
        <el-radio-group v-model="orderStatus" size="large" @change="handleStatusChange">
          <el-radio-button label="all">全部</el-radio-button>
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

          <!-- 卖家信息 -->
          <div class="seller-info" v-if="item.seller">
            <div class="seller-avatar">
              <el-avatar :size="40" :src="getImageUrl(item.seller.avatar)">
                {{ item.seller.name?.charAt(0) || '卖' }}
              </el-avatar>
            </div>
            <div class="seller-name">卖家：{{ item.seller.name }}</div>
            <el-button 
              type="primary" 
              link 
              size="small" 
              @click.stop="contactSeller(item.seller)"
            >
              联系卖家
            </el-button>
          </div>
        </div>

        <!-- 收货地址 -->
        <div class="address-info">
          <el-icon><Location /></el-icon>
          <span class="address-text">{{ item.order_address }}</span>
        </div>

        <!-- 物流信息（已发货时显示） -->
        <div class="shipping-info" v-if="item.order_state === 1">
          <el-steps :active="2" align-center finish-status="success" simple>
            <el-step title="已付款" />
            <el-step title="已发货" />
            <el-step title="待收货" />
          </el-steps>
          <div class="shipping-tip">
            <el-icon><InfoFilled /></el-icon>
            <span>卖家已发货，请耐心等待收货</span>
          </div>
        </div>

        <!-- 待发货提示 -->
        <div class="pending-tip" v-else>
          <el-icon><Warning /></el-icon>
          <span>卖家正在处理订单，请耐心等待发货</span>
        </div>

        <!-- 操作按钮 -->
        <div class="order-actions">
          <el-button 
            v-if="item.order_state === 0"
            type="warning" 
            size="large"
            @click="remindSeller(item)"
            :loading="remindingId === item.order_id"
          >
            提醒发货
          </el-button>
          <el-button 
            v-if="item.order_state === 1"
            type="success" 
            size="large"
            @click="confirmReceipt(item)"
          >
            确认收货
          </el-button>
          <el-button 
            type="info" 
            size="large"
            @click="viewOrderDetail(item)"
          >
            查看详情
          </el-button>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Location, Picture, InfoFilled, Warning } from '@element-plus/icons-vue'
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
const remindingId = ref(null)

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

// 获取订单列表
const getOrders = async () => {
  if (!currentUserId.value) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }

  loading.value = true
  try {
    const response = await request({
      url: `/order/list/${currentUserId.value}`,
      method: 'get'
    })

    if (response.code === 1) {
      allOrders.value = response.data
      console.log('订单列表:', allOrders.value)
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

// 提醒发货
const remindSeller = async (order) => {
  try {
    await ElMessageBox.confirm(
      `确定要提醒卖家发货吗？`, 
      '提醒发货', 
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'info'
      }
    )

    remindingId.value = order.order_id
    
    // 模拟提醒成功
    setTimeout(() => {
      ElMessage.success('已提醒卖家，请耐心等待')
      remindingId.value = null
    }, 1000)
    
    // 实际应该调用后端接口
    // const response = await request({
    //   url: `/order/remind/${order.order_id}`,
    //   method: 'post'
    // })
    
  } catch (error) {
    if (error !== 'cancel') {
      console.error('提醒失败:', error)
    }
    remindingId.value = null
  }
}

// 确认收货
const confirmReceipt = async (order) => {
  try {
    await ElMessageBox.confirm(
      `确认已收到商品「${order.goods.name}」吗？`, 
      '确认收货', 
      {
        confirmButtonText: '确认收货',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    
    ElMessage.success('确认收货成功，感谢您的购买！')
    
    // 实际应该调用后端接口更新订单状态
    // const response = await request({
    //   url: `/order/receipt/${order.order_id}`,
    //   method: 'put'
    // })
    
  } catch (error) {
    if (error !== 'cancel') {
      console.error('确认收货失败:', error)
    }
  }
}

// 联系卖家
const contactSeller = (seller) => {
  ElMessage.info(`功能开发中...\n卖家：${seller?.name || '未知'}`)
}

// 跳转到商品详情
const goToGoodsDetail = (goodsId) => {
  router.push(`/goodsxingxi?id=${goodsId}`)
}

// 页面加载时获取订单
onMounted(() => {
  getOrders()
})
</script>

<style scoped>
.my-orders-container {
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
  margin-bottom: 12px;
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
  -webkit-line-clamp: 2;  /* WebKit 内核浏览器的私有属性 */
  line-clamp: 2;          /* 标准属性，增加兼容性 */
  -webkit-box-orient: vertical;
  box-orient: vertical;    /* 标准属性，增加兼容性 */
  overflow: hidden;
}

.seller-info {
  min-width: 150px;
  padding-left: 20px;
  border-left: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.seller-avatar {
  border: 2px solid #409eff;
}

.seller-name {
  font-size: 14px;
  color: #606266;
  text-align: center;
}

.address-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  background-color: #f5f7fa;
  border-radius: 4px;
  font-size: 14px;
  color: #606266;
  margin-bottom: 16px;
}

.address-text {
  flex: 1;
  line-height: 1.6;
}

.shipping-info,
.pending-tip {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  border-radius: 4px;
  margin-bottom: 16px;
}

.shipping-info {
  background-color: #f0f9eb;
  color: #67c23a;
  flex-direction: column;
  align-items: flex-start;
}

.shipping-tip {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}

.pending-tip {
  background-color: #fdf6ec;
  color: #e6a23c;
}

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
  .my-orders-container {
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

  .seller-info {
    padding-left: 0;
    border-left: none;
    border-top: 1px solid #e4e7ed;
    padding-top: 12px;
    margin-top: 12px;
  }

  .order-actions {
    flex-direction: column;
  }

  .order-actions .el-button {
    width: 100%;
  }
}
</style>