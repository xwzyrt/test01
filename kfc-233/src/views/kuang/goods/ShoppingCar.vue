<template>
  <div class="shopping-cart">
    <!-- 顶部标题 -->
    <div class="cart-header">
      <h2>我的购物车</h2>
      <span class="cart-count" v-if="cartList.length > 0">共 {{ cartList.length }} 件商品</span>
    </div>

    <!-- 购物车为空 -->
    <el-empty v-if="cartList.length === 0 && !loading" description="购物车还是空的">
      <el-button type="primary" @click="goToHome">去首页逛逛</el-button>
    </el-empty>

    <!-- 购物车列表 -->
    <div v-else-if="cartList.length > 0" class="cart-content">
      <!-- 购物车表格 -->
      <el-table :data="cartList" style="width: 100%" v-loading="loading">
        <!-- 选择框列 -->
        <el-table-column width="50" align="center">
          <template #header>
            <el-checkbox 
              v-model="selectAll" 
              @change="handleSelectAll"
              :indeterminate="selectedItems.size > 0 && selectedItems.size < cartList.length"
            />
          </template>
          <template #default="{ row }">
            <el-checkbox 
              :model-value="selectedItems.has(row.cart_id)"
              @change="() => handleSelect(row.cart_id)"
            />
          </template>
        </el-table-column>

        <!-- 商品信息 -->
        <el-table-column label="商品信息" min-width="400">
          <template #default="{ row }">
            <div class="goods-info" @click="goToGoodsDetail(row.goods?.id)">
              <el-image 
                :src="getImageUrl(row.goods?.url)" 
                fit="cover"
                class="goods-image"
                :preview-src-list="[getImageUrl(row.goods?.url)]"
                preview-teleported
                @click.stop
              >
                <template #error>
                  <div class="image-error">
                    <el-icon><Picture /></el-icon>
                  </div>
                </template>
              </el-image>
              <div class="goods-detail">
                <div class="goods-name">{{ row.goods?.name || '未知商品' }}</div>
                <div class="seller-info">
                  <span class="seller-label">卖家：</span>
                  <span class="seller-name">{{ row.seller?.name || '未知卖家' }}</span>
                </div>
                <div class="add-time">加入时间：{{ formatDate(row.add_time) }}</div>
              </div>
            </div>
          </template>
        </el-table-column>

        <!-- 单价 -->
        <el-table-column label="单价" width="150" align="center">
          <template #default="{ row }">
            <span class="price">¥ {{ formatPrice(row.goods?.price) }}</span>
          </template>
        </el-table-column>

        <!-- 操作 -->
        <el-table-column label="操作" width="150" align="center">
          <template #default="{ row }">
            <el-button 
              type="danger" 
              link
              @click="handleRemove(row.cart_id)"
            >
              移除
            </el-button>
            <el-button 
              type="primary" 
              link
              @click="goToGoodsDetail(row.goods?.id)"
            >
              查看商品
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 底部操作栏 -->
      <div class="cart-footer">
        <div class="footer-left">
          <el-checkbox 
            v-model="selectAll" 
            @change="handleSelectAll"
            :indeterminate="selectedItems.size > 0 && selectedItems.size < cartList.length"
          >
            全选
          </el-checkbox>
          <el-button type="danger" link @click="handleClearCart">
            清空购物车
          </el-button>
        </div>
        
        <div class="footer-right">
          <div class="total-info">
            <span class="total-label">已选商品 {{ selectedCount }} 件</span>
            <span class="total-price-label">合计：</span>
            <span class="total-price">¥ {{ formatPrice(totalPrice) }}</span>
          </div>
          <el-button 
            type="danger" 
            size="large" 
            class="checkout-btn"
            @click="handleCheckout"
            :disabled="selectedCount === 0"
          >
            去结算
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Picture } from '@element-plus/icons-vue'
import { h } from 'vue'
import request from '@/utils/reques'
import { useUserStore } from '@/stores/userStore'


const router = useRouter()
const userStore = useUserStore()

// 初始化用户信息
userStore.initUserInfo?.()

// 购物车数据
const cartList = ref([])
const loading = ref(false)

// 图片基础URL
const imageBaseUrl = 'http://127.0.0.1:8899'

// 获取当前用户ID
const currentUserId = computed(() => userStore.userInfo?.id)

// 全选状态
const selectAll = ref(false)
const selectedItems = ref(new Set())

// 计算选中的商品数量
const selectedCount = computed(() => selectedItems.value.size)

// 添加状态变量
const checkoutLoading = ref(false)

// 计算总价（每个商品只计一次价格，因为数量固定为1）
const totalPrice = computed(() => {
  let total = 0
  cartList.value.forEach(item => {
    if (selectedItems.value.has(item.cart_id)) {
      // 确保价格是有效数字
      const price = parseFloat(item.goods?.price) || 0
      total += price
    }
  })
  return total
})

// 获取完整图片URL
const getImageUrl = (url) => {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return `${imageBaseUrl}${url}`
}

// 格式化价格
const formatPrice = (price) => {
  if (price === undefined || price === null) return '0.00'
  const num = parseFloat(price)
  if (isNaN(num)) return '0.00'
  return num.toFixed(2)
}

// 格式化时间
const formatDate = (dateStr) => {
  if (!dateStr) return '未知'
  return dateStr
}

// 获取购物车列表
const fetchCartList = async () => {
  if (!currentUserId.value) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }

  loading.value = true
  try {
    const response = await request({
      url: `/cart/list/${currentUserId.value}`,
      method: 'get'
    })

    if (response.code === 1) {
      cartList.value = (response.data || []).map(item => ({
        ...item,
        selected: false
      }))
      console.log('购物车列表:', cartList.value)
    } else {
      ElMessage.error(response.message || '获取购物车失败')
    }
  } catch (error) {
    console.error('获取购物车失败:', error)
    ElMessage.error('获取购物车失败')
  } finally {
    loading.value = false
  }
}

// 移除商品
const handleRemove = async (cartId) => {
  try {
    await ElMessageBox.confirm('确定要将该商品移出购物车吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    const response = await request({
      url: `/cart/remove/${cartId}`,
      method: 'delete'
    })

    if (response.code === 1) {
      ElMessage.success('已移出购物车')
      await fetchCartList()
    } else {
      ElMessage.error(response.message || '移除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('移除失败:', error)
      ElMessage.error('移除失败')
    }
  }
}

// 清空购物车
const handleClearCart = async () => {
  if (!currentUserId.value) return

  try {
    await ElMessageBox.confirm('确定要清空购物车吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    const response = await request({
      url: `/cart/clear/${currentUserId.value}`,
      method: 'delete'
    })

    if (response.code === 1) {
      ElMessage.success('购物车已清空')
      cartList.value = []
      selectedItems.value.clear()
      selectAll.value = false
    } else {
      ElMessage.error(response.message || '清空失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('清空失败:', error)
      ElMessage.error('清空失败')
    }
  }
}

// 单选
const handleSelect = (cartId) => {
  if (selectedItems.value.has(cartId)) {
    selectedItems.value.delete(cartId)
  } else {
    selectedItems.value.add(cartId)
  }
  // 更新全选状态
  selectAll.value = selectedItems.value.size === cartList.value.length
}

// 全选/取消全选
const handleSelectAll = (value) => {
  if (value) {
    // 全选
    cartList.value.forEach(item => {
      selectedItems.value.add(item.cart_id)
    })
  } else {
    // 取消全选
    selectedItems.value.clear()
  }
  selectAll.value = value
}

// 去结算
const handleCheckout = async () => {
  if (selectedCount.value === 0) {
    ElMessage.warning('请选择要结算的商品')
    return
  }
  
  if (!currentUserId.value) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }

  const selectedGoods = cartList.value
    .filter(item => selectedItems.value.has(item.cart_id))
    .map(item => ({
      id: item.goods?.id,
      name: item.goods?.name,
      price: item.goods?.price,
      cart_id: item.cart_id
    }))

  try {
    // 获取用户的收货地址列表
    const addressResponse = await request({
      url: `/address/list/${currentUserId.value}`,
      method: 'get'
    })

    if (addressResponse.code !== 1 || addressResponse.data.length === 0) {
      // 没有地址，提示添加
      try {
        await ElMessageBox.confirm(
          '您还没有收货地址，是否现在添加？', 
          '提示', 
          {
            confirmButtonText: '去添加',
            cancelButtonText: '暂不购买',
            type: 'info'
          }
        )
        router.push('/address')
        return
      } catch {
        return
      }
    }

    const addressList = addressResponse.data
    
    // 选择收货地址
    const selectedAddress = await new Promise((resolve, reject) => {
      const box = ElMessageBox({
        title: '选择收货地址',
        message: h('div', null, [
          h('div', { style: 'margin-bottom: 15px; color: #606266;' }, '请选择收货地址：'),
          ...addressList.map((addr) => 
            h('div', { 
              style: `
                padding: 12px;
                margin-bottom: 10px;
                border: 1px solid #e4e7ed;
                border-radius: 4px;
                cursor: pointer;
                transition: all 0.3s;
              `,
              class: 'address-option',
              onClick: (e) => {
                document.querySelectorAll('.address-option').forEach(el => {
                  el.style.backgroundColor = '#fff'
                  el.style.borderColor = '#e4e7ed'
                })
                e.currentTarget.style.backgroundColor = '#fef0f0'
                e.currentTarget.style.borderColor = '#f56c6c'
                window.selectedAddress = addr
              }
            }, [
              h('div', { style: 'font-weight: 500; margin-bottom: 4px;' }, `收货地址`),
              h('div', { style: 'color: #606266;' }, addr.address),
              h('div', { style: 'font-size: 12px; color: #909399; margin-top: 5px;' }, 
                `添加时间：${formatDate(addr.ctime)}`
              )
            ])
          )
        ]),
        showCancelButton: true,
        confirmButtonText: '确认购买',
        cancelButtonText: '取消',
        closeOnClickModal: false,
        beforeClose: (action, instance, done) => {
          if (action === 'confirm') {
            if (!window.selectedAddress) {
              ElMessage.warning('请选择收货地址')
              return
            }
            done()
            resolve(window.selectedAddress)
          } else {
            done()
            reject('cancel')
          }
        }
      })

      box.catch(() => {
        reject('cancel')
      })
    })

    // 清除保存的地址
    const addressToUse = selectedAddress
    delete window.selectedAddress

    // 确认购买
    await ElMessageBox.confirm(
      `确认购买以下 ${selectedGoods.length} 件商品吗？\n\n${selectedGoods.map(g => `· ${g.name}`).join('\n')}\n\n收货地址：${addressToUse.address}`, 
      '确认订单', 
      {
        confirmButtonText: '确认购买',
        cancelButtonText: '取消',
        type: 'info',
        width: '500px',
        dangerouslyUseHTMLString: true
      }
    )

    // 显示购买进度
    checkoutLoading.value = true
    const msg = ElMessage({
    message: '正在处理订单...',
      type: 'info',
      duration: 0,
      showClose: true
    })
    
    let successCount = 0
    let failCount = 0
    const failGoods = []

    // 逐个购买商品
    for (const goods of selectedGoods) {
      try {
        const orderResponse = await request({
          url: '/order/create',
          method: 'post',
          data: {
            user_id: currentUserId.value,
            goods_id: goods.id,
            address_id: addressToUse.id
          }
        })

        if (orderResponse.code === 1) {
          successCount++
          // 购买成功后从购物车移除该商品
          await request({
            url: `/cart/remove/${goods.cart_id}`,
            method: 'delete'
          })
        } else {
          failCount++
          failGoods.push(goods.name)
        }
      } catch (error) {
        console.error(`购买商品 ${goods.name} 失败:`, error)
        failCount++
        failGoods.push(goods.name)
      }
    }

    // 关闭加载提示
    msg.close()
    checkoutLoading.value = false

    // 显示购买结果
    if (successCount > 0) {
      ElMessage.success(`成功购买 ${successCount} 件商品！`)
      if (failCount > 0) {
        ElMessage.warning(`${failCount} 件商品购买失败：${failGoods.join('、')}`)
      }
      // 刷新购物车列表
      await fetchCartList()
      // 清空选中状态
      selectedItems.value.clear()
      selectAll.value = false
    } else {
      ElMessage.error('购买失败，请重试')
    }

  } catch (error) {
    delete window.selectedAddress
    checkoutLoading.value = false
    if (error !== 'cancel') {
      console.error('购买失败:', error)
      ElMessage.error('购买失败：' + (error.message || '未知错误'))
    }
  }
}

// 去首页
const goToHome = () => {
  router.push('/zhuye')
}

// 去商品详情
const goToGoodsDetail = (goodsId) => {
  if (goodsId) {
    router.push(`/goods/detail?id=${goodsId}`)
  }
}

// 检查登录状态
const checkLogin = () => {
  if (!currentUserId.value) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return false
  }
  return true
}

// 页面加载
onMounted(() => {
  if (checkLogin()) {
    fetchCartList()
  }
})
</script>

<style scoped>
.shopping-cart {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  min-height: calc(100vh - 120px);
  background-color: #f5f7fa;
}

/* 头部样式 */
.cart-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
  padding: 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.cart-header h2 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.cart-count {
  font-size: 14px;
  color: #909399;
}

/* 购物车内容 */
.cart-content {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

/* 商品信息样式 */
.goods-info {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 8px 0;
  cursor: pointer;
}

.goods-image {
  width: 80px;
  height: 80px;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #e4e7ed;
  background-color: #f5f7fa;
}

.goods-image :deep(.el-image__inner) {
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
  font-weight: 500;
  color: #303133;
  margin-bottom: 8px;
  line-height: 1.4;
}

.seller-info {
  font-size: 13px;
  color: #606266;
  margin-bottom: 4px;
}

.seller-label {
  color: #909399;
}

.seller-name {
  color: #409eff;
}

.add-time {
  font-size: 12px;
  color: #909399;
}

/* 价格样式 */
.price {
  font-size: 18px;
  color: #f56c6c;
  font-weight: 600;
}

/* 底部样式 */
.cart-footer {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #e4e7ed;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.footer-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.footer-right {
  display: flex;
  align-items: center;
  gap: 30px;
}

.total-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.total-label {
  font-size: 14px;
  color: #606266;
}

.total-price-label {
  font-size: 14px;
  color: #606266;
}

.total-price {
  font-size: 24px;
  font-weight: bold;
  color: #f56c6c;
}

.checkout-btn {
  min-width: 120px;
  height: 40px;
  font-size: 16px;
  font-weight: 500;
  background: linear-gradient(135deg, #f56c6c, #e64242);
  border: none;
}

.checkout-btn:hover {
  opacity: 0.9;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(245, 108, 108, 0.3);
}

.checkout-btn.is-disabled {
  background: #c0c4cc;
  opacity: 0.5;
}

/* 表格样式覆盖 */
:deep(.el-table) {
  border-radius: 8px;
}

:deep(.el-table th) {
  background-color: #f5f7fa;
  color: #606266;
  font-weight: 500;
}

:deep(.el-table td) {
  padding: 16px 0;
}

:deep(.el-checkbox) {
  margin-right: 8px;
}

/* 响应式设计 */
@media (max-width: 992px) {
  .cart-footer {
    flex-direction: column;
    gap: 20px;
  }

  .footer-right {
    width: 100%;
    justify-content: space-between;
  }
}

@media (max-width: 768px) {
  .shopping-cart {
    padding: 10px;
  }

  .cart-header {
    padding: 15px;
  }

  .cart-header h2 {
    font-size: 20px;
  }

  .goods-info {
    flex-direction: column;
    align-items: flex-start;
  }

  .goods-image {
    width: 100%;
    height: 160px;
  }

  .footer-right {
    flex-direction: column;
    gap: 10px;
  }

  .total-info {
    flex-wrap: wrap;
  }

  .checkout-btn {
    width: 100%;
  }
}

/* 动画效果 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* 空状态样式 */
:deep(.el-empty) {
  padding: 80px 0;
  background: white;
  border-radius: 12px;
}

:deep(.el-empty__description) {
  margin-top: 20px;
}
</style>