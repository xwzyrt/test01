<script setup>
//商品信息页
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ShoppingCart, Delete } from '@element-plus/icons-vue'
import request from '@/utils/reques'
import { useUserStore } from '@/stores/userStore'
import { h } from 'vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()  // 获取用户 store

// 初始化用户信息
userStore.initUserInfo?.() // 如果存在 initUserInfo 方法则调用

const imageBaseUrl = 'http://127.0.0.1:8899'

// 商品数据
const goodsDetail = ref(null)
const loading = ref(false)

// 评论相关
const commentDialogVisible = ref(false)
const commentForm = ref({
  content: '',
  rating: 5
})
const submittingComment = ref(false)

// 获取当前用户ID（计算属性，确保响应式）
const currentUserId = computed(() => {
  // 从 userStore 获取用户信息
  const userId = userStore.userInfo?.id
  console.log('当前用户ID:', userId, '用户信息:', userStore.userInfo)
  return userId
})

// 检查是否已登录
const isLoggedIn = computed(() => {
  return !!currentUserId.value
})

// 检查是否是自己的商品
const isOwnGoods = computed(() => {
  if (!goodsDetail.value || !goodsDetail.value.seller) return false
  return goodsDetail.value.seller.id == currentUserId.value
})

// 检查当前用户是否已评论
const hasCommented = computed(() => {
  if (!isLoggedIn.value || !goodsDetail.value?.comments) return false
  return goodsDetail.value.comments.some(comment => comment.user_id == currentUserId.value)
})

// 获取商品详情
const getGoodsDetail = async () => {
  const goodsId = route.query.id
  if (!goodsId) {
    ElMessage.error('商品ID不存在')
    router.back()
    return
  }

  loading.value = true
  try {
    const response = await request({
      url: `/goods/detail/${goodsId}`,
      method: 'get'
    })

    if (response.code === 1) {
      goodsDetail.value = response.data
      console.log('商品详情:', goodsDetail.value)
    } else {
      ElMessage.error(response.message || '获取商品详情失败')
    }
  } catch (error) {
    console.error('获取商品详情失败:', error)
    ElMessage.error('获取商品详情失败')
  } finally {
    loading.value = false
  }
}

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
  return dateStr
}

// 联系卖家
const contactSeller = () => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录')
    router.push({
      path: '/login',
      query: { redirect: router.currentRoute.value.fullPath }
    })
    return
  }
  ElMessage.info('联系卖家功能开发中...')
}

// 打开评论对话框
const openCommentDialog = () => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录后再评论')
    router.push({
      path: '/login',
      query: { redirect: router.currentRoute.value.fullPath }
    })
    return
  }

  if (isOwnGoods.value) {
    ElMessage.warning('不能评论自己的商品')
    return
  }

  if (hasCommented.value) {
    ElMessage.warning('您已经评论过该商品')
    return
  }

  commentForm.value = {
    content: '',
    rating: 5
  }
  commentDialogVisible.value = true
}

// 加入购物车
const addToCart = async () => {
  console.log('点击加入购物车，当前用户ID:', currentUserId.value)
  
  // 检查是否登录
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录')
    router.push({
      path: '/login',
      query: { redirect: router.currentRoute.value.fullPath }
    })
    return
  }

  // 检查商品数据
  if (!goodsDetail.value) {
    ElMessage.error('商品信息不存在')
    return
  }

  // 检查是否是自己发布的商品
  if (isOwnGoods.value) {
    ElMessage.warning('不能添加自己发布的商品到购物车')
    return
  }

  try {
    const response = await request({
      url: '/cart/add',
      method: 'post',
      data: {
        user_id: currentUserId.value,
        goods_id: goodsDetail.value.id
      }
    })

    if (response.code === 1) {
      ElMessage.success('成功加入购物车')
    } else {
      ElMessage.error(response.message || '加入购物车失败')
    }
  } catch (error) {
    console.error('加入购物车失败:', error)
    ElMessage.error('加入购物车失败')
  }
}

// 立即购买
const buyNow = async () => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录')
    router.push({
      path: '/login',
      query: { redirect: router.currentRoute.value.fullPath }
    })
    return
  }
  
  if (isOwnGoods.value) {
    ElMessage.warning('不能购买自己的商品')
    return
  }

  if (goodsDetail.value.goods_state === 1) {
    ElMessage.warning('该商品已售出，无法购买')
    return
  }

  try {
    // 获取地址列表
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
        router.push('/user/address')
        return
      } catch {
        return
      }
    }

    const addressList = addressResponse.data
    
    // 使用 Promise 包装地址选择
    const selectedAddress = await new Promise((resolve, reject) => {
      // 创建地址选择框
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
                // 移除其他选项的高亮
                document.querySelectorAll('.address-option').forEach(el => {
                  el.style.backgroundColor = '#fff'
                  el.style.borderColor = '#e4e7ed'
                })
                // 高亮当前选项
                e.currentTarget.style.backgroundColor = '#fef0f0'
                e.currentTarget.style.borderColor = '#f56c6c'
                // 存储选中的地址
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

      // 处理取消情况
      box.catch(() => {
        reject('cancel')
      })
    })

    // 清除保存的地址
    const addressToUse = selectedAddress
    delete window.selectedAddress

    // 确认购买
    await ElMessageBox.confirm(
      `确认购买商品「${goodsDetail.value.goods_name}」吗？\n\n收货地址：${addressToUse.address}`, 
      '确认订单', 
      {
        confirmButtonText: '确认购买',
        cancelButtonText: '取消',
        type: 'info',
        width: '500px'
      }
    )

    // 提交订单
    const orderResponse = await request({
      url: '/order/create',
      method: 'post',
      data: {
        user_id: currentUserId.value,
        goods_id: goodsDetail.value.id,
        address_id: addressToUse.id
      }
    })

    if (orderResponse.code === 1) {
      ElMessage.success('购买成功！')
      await getGoodsDetail()
    } else {
      ElMessage.error(orderResponse.message || '购买失败')
    }

  } catch (error) {
    // 清除保存的地址
    delete window.selectedAddress
    if (error !== 'cancel') {
      console.error('购买失败:', error)
      ElMessage.error('购买失败：' + (error.message || '未知错误'))
    }
  }
}

// 提交评论
const submitComment = async () => {
  if (!commentForm.value.content.trim()) {
    ElMessage.warning('请输入评论内容')
    return
  }

  submittingComment.value = true
  try {
    const response = await request({
      url: '/comment/add',
      method: 'post',
      data: {
        user_id: currentUserId.value,
        goods_id: goodsDetail.value.id,
        content: commentForm.value.content,
        rating: commentForm.value.rating
      }
    })

    if (response.code === 1) {
      ElMessage.success('评论成功')
      commentDialogVisible.value = false
      // 重新获取商品详情，刷新评论列表
      await getGoodsDetail()
    } else {
      ElMessage.error(response.message || '评论失败')
    }
  } catch (error) {
    console.error('评论失败:', error)
    ElMessage.error('评论失败')
  } finally {
    submittingComment.value = false
  }
}

// 删除评论
const deleteComment = async (commentId) => {
  try {
    await ElMessageBox.confirm('确定要删除这条评论吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    const response = await request({
      url: `/comment/delete/${commentId}`,
      method: 'delete'
    })

    if (response.code === 1) {
      ElMessage.success('删除成功')
      // 重新获取商品详情，刷新评论列表
      await getGoodsDetail()
    } else {
      ElMessage.error(response.message || '删除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除评论失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 计算平均评分
const averageRating = computed(() => {
  if (!goodsDetail.value?.comments?.length) return 0
  const sum = goodsDetail.value.comments.reduce((acc, cur) => acc + cur.rating, 0)
  return (sum / goodsDetail.value.comments.length).toFixed(1)
})

// 评分分布
const ratingDistribution = computed(() => {
  const distribution = { 5: 0, 4: 0, 3: 0, 2: 0, 1: 0 }
  if (!goodsDetail.value?.comments?.length) return distribution
  
  goodsDetail.value.comments.forEach(comment => {
    // 直接访问，因为 distribution 是我们自己创建的对象
    if (distribution[comment.rating] !== undefined) {
      distribution[comment.rating]++
    }
  })
  return distribution
})

// 页面加载时检查用户状态
onMounted(() => {
  console.log('商品信息页加载，当前用户状态:', {
    isLoggedIn: isLoggedIn.value,
    userId: currentUserId.value,
    userInfo: userStore.userInfo
  })
  
  getGoodsDetail()
})
</script>
<template>
  <div class="goods-detail-container" v-loading="loading">
    <!-- 添加登录状态提示 -->
    <div v-if="!isLoggedIn" class="login-tip">
      <el-alert
        title="您还未登录，登录后才能购买商品"
        type="info"
        :closable="false"
        show-icon
      >
        <template #action>
          <el-button size="small" type="primary" @click="router.push('/login')">
            立即登录
          </el-button>
        </template>
      </el-alert>
    </div>

    <div class="detail-wrapper" v-if="goodsDetail">
      <!-- 面包屑导航 -->
      <div class="breadcrumb">
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/zhuye' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item>商品详情</el-breadcrumb-item>
          <el-breadcrumb-item>{{ goodsDetail.goods_name }}</el-breadcrumb-item>
        </el-breadcrumb>
      </div>

      <!-- 商品基本信息区域 -->
      <div class="goods-basic">
        <!-- 左侧：商品图片 -->
        <div class="goods-gallery">
          <div class="main-image">
            <el-image
              :src="getImageUrl(goodsDetail.goods_url)"
              fit="contain"
              :preview-src-list="[getImageUrl(goodsDetail.goods_url)]"
              preview-teleported
            />
          </div>
        </div>

        <!-- 右侧：商品信息 -->
        <div class="goods-info">
          <h1 class="goods-name">{{ goodsDetail.goods_name }}</h1>
          
          <div class="goods-price-box">
            <span class="price-label">价格</span>
            <span class="price">¥ {{ formatPrice(goodsDetail.goods_price) }}</span>
          </div>

          <div class="goods-meta">
            <div class="meta-item">
              <span class="meta-label">发布时间</span>
              <span class="meta-value">{{ formatDate(goodsDetail.ctime) }}</span>
            </div>
            <div class="meta-item" v-if="goodsDetail.comments?.length">
              <span class="meta-label">商品评分</span>
              <span class="meta-value">
                <el-rate
                  v-model="averageRating"
                  disabled
                  show-score
                  text-color="#ff9900"
                  score-template="{value} 分"
                />
              </span>
            </div>
          </div>

          <!-- 卖家信息 -->
          <div class="seller-info">
            <div class="seller-title">卖家信息</div>
            <div class="seller-detail">
              <el-avatar 
                :size="48" 
                :src="getImageUrl(goodsDetail.seller?.avatar)"
                class="seller-avatar"
              >
                {{ goodsDetail.seller?.name?.charAt(0) || '商' }}
              </el-avatar>
              <div class="seller-text">
                <div class="seller-name">{{ goodsDetail.seller?.name || '未知卖家' }}</div>
                <el-button 
                  type="primary" 
                  link 
                  @click="contactSeller"
                  :disabled="!isLoggedIn"
                >
                  {{ isLoggedIn ? '' : '登录后联系卖家' }}
                </el-button>
              </div>
            </div>
          </div>

          <!-- 操作按钮 - 简化逻辑，确保按钮可点击 -->
          <div class="action-buttons">
            <!-- 未登录状态 -->
            <template v-if="!isLoggedIn">
              <el-button 
                type="warning" 
                size="large" 
                :icon="ShoppingCart"
                @click="addToCart"
                class="cart-btn"
              >
                登录后加入购物车
              </el-button>
              <el-button 
                type="danger" 
                size="large"
                @click="buyNow"
                class="buy-btn"
              >
                登录后购买
              </el-button>
            </template>

            <!-- 已登录但查看自己的商品 -->
            <template v-else-if="isOwnGoods">
              <el-button 
                type="warning" 
                size="large" 
                :icon="ShoppingCart"
                class="cart-btn"
                disabled
              >
                不能购买自己的商品
              </el-button>
              <el-button 
                type="danger" 
                size="large"
                class="buy-btn"
                disabled
              >
                不能购买自己的商品
              </el-button>
            </template>

            <!-- 已登录且查看他人商品 - 按钮可点击 -->
            <template v-else>
              <el-button 
                type="warning" 
                size="large" 
                :icon="ShoppingCart"
                @click="addToCart"
                class="cart-btn"
              >
                加入购物车
              </el-button>
              <el-button 
                type="danger" 
                size="large"
                @click="buyNow"
                class="buy-btn"
              >
                立即购买
              </el-button>
            </template>
          </div>
        </div>
      </div>

      <!-- 商品详情区域 -->
      <div class="goods-detail">
        <el-tabs>
          <el-tab-pane label="商品介绍">
            <div class="goods-intro-content">
              {{ goodsDetail.goods_intro || '暂无商品介绍' }}
            </div>
          </el-tab-pane>
          
          <el-tab-pane :label="`商品评价 (${goodsDetail.comments?.length || 0})`">
            <div class="comments-section">
              <!-- 评分概览 -->
              <div class="rating-overview" v-if="goodsDetail.comments?.length > 0">
                <div class="average-rating">
                  <div class="rating-number">{{ averageRating }}</div>
                  <div class="rating-star">
                    <el-rate v-model="averageRating" disabled />
                  </div>
                  <div class="rating-count">{{ goodsDetail.comments.length }}人评价</div>
                </div>
                <div class="rating-distribution">
                  <div v-for="star in 5" :key="star" class="distribution-item">
                    <span class="star-label">{{ 6-star }}星</span>
                    <el-progress 
                      :percentage="(ratingDistribution[6-star] / goodsDetail.comments.length) * 100 || 0"
                      :format="() => ratingDistribution[6-star]"
                      color="#f5a623"
                    />
                  </div>
                </div>
              </div>

              <!-- 评论操作按钮 -->
              <div class="comment-actions" v-if="isLoggedIn && !isOwnGoods && !hasCommented">
                <el-button type="primary" @click="openCommentDialog">
                  发表评价
                </el-button>
              </div>

              <!-- 评价列表 -->
              <div v-if="goodsDetail.comments?.length > 0" class="comments-list">
                <div v-for="comment in goodsDetail.comments" :key="comment.id" class="comment-item">
                  <div class="comment-header">
                    <el-avatar :size="40" :src="getImageUrl(comment.avatar)" class="comment-avatar">
                      {{ comment.user_name?.charAt(0) || '用' }}
                    </el-avatar>
                    <div class="comment-user">
                      <div class="user-info">
                        <span class="user-name">{{ comment.user_name }}</span>
                        <span class="comment-time">{{ formatDate(comment.time) }}</span>
                      </div>
                      <div class="comment-rating">
                        <el-rate v-model="comment.rating" disabled />
                      </div>
                    </div>
                    <!-- 删除按钮（只有自己的评论显示） -->
                    <el-button 
                      v-if="isLoggedIn && comment.user_id == currentUserId"
                      type="danger" 
                      :icon="Delete" 
                      circle 
                      size="small"
                      @click="deleteComment(comment.id)"
                      class="delete-comment-btn"
                    />
                  </div>
                  <div class="comment-content">
                    {{ comment.content }}
                  </div>
                </div>
              </div>
              <el-empty v-else description="暂无评价，快来发表第一条评价吧！" />
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>

    <!-- 评论对话框 -->
    <el-dialog
      v-model="commentDialogVisible"
      title="发表评价"
      width="500px"
      destroy-on-close
    >
      <el-form :model="commentForm" label-width="80px">
        <el-form-item label="评分">
          <el-rate v-model="commentForm.rating" />
        </el-form-item>
        <el-form-item label="评价内容">
          <el-input
            v-model="commentForm.content"
            type="textarea"
            :rows="4"
            placeholder="请输入您的评价内容..."
            maxlength="255"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="commentDialogVisible = false">取消</el-button>
          <el-button 
            type="primary" 
            @click="submitComment"
            :loading="submittingComment"
          >
            发表评价
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.login-tip {
  margin-bottom: 20px;
}

.goods-detail-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  min-height: calc(100vh - 120px);
}

.breadcrumb {
  margin-bottom: 20px;
}

/* 商品基本信息区域 */
.goods-basic {
  display: flex;
  gap: 40px;
  background: white;
  border-radius: 12px;
  padding: 30px;
  margin-bottom: 30px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

/* 左侧图片区域 */
.goods-gallery {
  flex: 0 0 400px;
}

.main-image {
  width: 100%;
  aspect-ratio: 1;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
  background-color: #f5f7fa;
}

.main-image :deep(.el-image) {
  width: 100%;
  height: 100%;
}

.main-image :deep(.el-image__inner) {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

/* 右侧信息区域 */
.goods-info {
  flex: 1;
}

.goods-name {
  margin: 0 0 20px 0;
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.goods-price-box {
  background-color: #fdf5f5;
  padding: 15px 20px;
  border-radius: 8px;
  margin-bottom: 20px;
  display: flex;
  align-items: baseline;
  gap: 20px;
}

.price-label {
  font-size: 14px;
  color: #606266;
}

.price {
  font-size: 32px;
  font-weight: bold;
  color: #f56c6c;
}

.goods-meta {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #e4e7ed;
}

.meta-item {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.meta-label {
  width: 80px;
  font-size: 14px;
  color: #909399;
}

.meta-value {
  font-size: 14px;
  color: #303133;
}

/* 卖家信息 */
.seller-info {
  margin-bottom: 30px;
}

.seller-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 15px;
}

.seller-detail {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 8px;
}

.seller-avatar {
  border: 2px solid #409eff;
}

.seller-text {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.seller-name {
  font-size: 16px;
  font-weight: 500;
  color: #303133;
}

/* 操作按钮 */
.action-buttons {
  display: flex;
  gap: 20px;
}

.cart-btn {
  flex: 1;
  background: linear-gradient(135deg, #ffa726, #fb8c00);
  border: none;
  color: white;
  font-size: 16px;
  font-weight: 500;
}

.buy-btn {
  flex: 1;
  background: linear-gradient(135deg, #f56c6c, #e64242);
  border: none;
  color: white;
  font-size: 16px;
  font-weight: 500;
}

.cart-btn:not(.is-disabled):hover,
.buy-btn:not(.is-disabled):hover {
  opacity: 0.9;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.cart-btn.is-disabled,
.buy-btn.is-disabled {
  opacity: 0.5;
  cursor: not-allowed;
  background: #c0c4cc;
}

/* 商品详情区域 */
.goods-detail {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.goods-intro-content {
  padding: 20px;
  line-height: 1.8;
  color: #606266;
  min-height: 200px;
}

/* 评论区 */
.comments-section {
  min-height: 200px;
}

/* 评分概览 */
.rating-overview {
  display: flex;
  gap: 40px;
  padding: 20px;
  background-color: #f9f9f9;
  border-radius: 8px;
  margin-bottom: 20px;
}

.average-rating {
  text-align: center;
  min-width: 150px;
}

.rating-number {
  font-size: 48px;
  font-weight: bold;
  color: #f5a623;
  line-height: 1;
}

.rating-star {
  margin: 10px 0;
}

.rating-count {
  font-size: 14px;
  color: #909399;
}

.rating-distribution {
  flex: 1;
}

.distribution-item {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.star-label {
  font-size: 14px;
  color: #606266;
  width: 40px;
}

.distribution-item :deep(.el-progress) {
  flex: 1;
}

.distribution-item :deep(.el-progress__text) {
  font-size: 12px !important;
  color: #909399;
}

/* 评论操作按钮 */
.comment-actions {
  text-align: right;
  margin-bottom: 20px;
}

.comments-list {
  padding: 20px;
}

.comment-item {
  padding: 20px;
  border-bottom: 1px solid #e4e7ed;
  transition: background-color 0.3s;
}

.comment-item:hover {
  background-color: #fafafa;
}

.comment-item:last-child {
  border-bottom: none;
}

.comment-header {
  display: flex;
  gap: 12px;
  margin-bottom: 10px;
  position: relative;
}

.comment-avatar {
  border: 1px solid #e4e7ed;
}

.comment-user {
  flex: 1;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 4px;
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.comment-time {
  font-size: 12px;
  color: #909399;
}

.comment-rating :deep(.el-rate) {
  height: 20px;
  line-height: 20px;
}

.comment-rating :deep(.el-rate__icon) {
  font-size: 14px;
  margin-right: 2px;
}

.delete-comment-btn {
  position: absolute;
  right: 0;
  top: 0;
  opacity: 0;
  transition: opacity 0.3s;
}

.comment-item:hover .delete-comment-btn {
  opacity: 1;
}

.comment-content {
  padding-left: 52px;
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
}

/* 响应式设计 */
@media (max-width: 992px) {
  .goods-basic {
    flex-direction: column;
  }
  
  .goods-gallery {
    flex: 0 0 auto;
    max-width: 400px;
    margin: 0 auto;
  }
  
  .rating-overview {
    flex-direction: column;
    gap: 20px;
  }
}

@media (max-width: 768px) {
  .goods-detail-container {
    padding: 10px;
  }
  
  .goods-basic {
    padding: 20px;
  }
  
  .goods-name {
    font-size: 20px;
  }
  
  .price {
    font-size: 28px;
  }
  
  .action-buttons {
    flex-direction: column;
  }
  
  .user-info {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
  
  .comment-content {
    padding-left: 0;
  }
}
</style>