<template>
  <div class="home-container">
    <!-- 标题区：猜你喜欢 + 装饰 -->
    <div class="section-header">
      <span class="title">猜你喜欢</span>
      <span class="subtitle">· 为你精选 ·</span>
      <span v-if="goodsList.length > 0" class="count">
        已加载 {{ goodsList.length }} 件商品
      </span>
    </div>

    <!-- 商品列表 -->
    <div class="goods-grid" v-loading="loading">
      <!-- 显示商品数量提示 -->
      <div v-if="goodsList.length === 0 && !loading" class="no-goods">
        <el-empty description="暂无其他商品" />
      </div>

      <div 
        v-for="item in goodsList" 
        :key="item.id" 
        class="goods-card" 
        :class="{ 'sold-out': item.goods_state === 1 }"
        @click="handleCardClick(item)"
      >
        <!-- 已售罄标记 -->
        <div v-if="item.goods_state === 1" class="sold-out-badge">
          <el-tag type="danger" effect="dark" size="small">已售罄</el-tag>
        </div>

        <!-- 商品图片 -->
        <div class="goods-image">
          <el-image
            :src="getImageUrl(item.goods_url)"
            fit="cover"
            :lazy="true"
          >
            <template #error>
              <div class="image-error">
                <el-icon><Picture /></el-icon>
                <span>暂无图片</span>
              </div>
            </template>
          </el-image>
        </div>

        <!-- 商品信息 -->
        <div class="goods-info">
          <h4 class="goods-name">{{ item.goods_name }}</h4>
          <p class="goods-price" :class="{ 'sold-out-price': item.goods_state === 1 }">
            ¥ {{ formatPrice(item.goods_price) }}
          </p>
          
          <!-- 卖家信息 -->
          <div class="seller-info">
            <el-avatar 
              :size="24" 
              :src="getSellerAvatar(item.seller?.avatar)"
              class="seller-avatar"
            >
              {{ item.seller?.name?.charAt(0) || '商' }}
            </el-avatar>
            <span class="seller-name">{{ item.seller?.name || '未知卖家' }}</span>
            
            <!-- 显示"我的商品"标签 -->
            <el-tag v-if="isOwnGoods(item.seller?.id)" size="small" type="info" effect="plain">
              我的商品
            </el-tag>
          </div>
        </div>
      </div>
    </div>

    <!-- 加载更多区域 -->
    <div class="load-more" v-if="goodsList.length > 0">
      <el-button 
        v-if="hasMore" 
        :loading="loadingMore" 
        @click="loadMore"
        type="primary"
        plain
      >
        {{ loadingMore ? '加载中...' : '加载更多' }}
      </el-button>
      <div v-else class="no-more">
        <el-divider>
          <span class="no-more-text">— 已经到底了 —</span>
        </el-divider>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Picture } from '@element-plus/icons-vue'
import request from '@/utils/reques'
import { useUserStore } from '@/stores/userStore'

const router = useRouter()
const userStore = useUserStore()
const imageBaseUrl = 'http://127.0.0.1:8899'

// 商品列表
const goodsList = ref([])
const loading = ref(false)
const loadingMore = ref(false)
const currentOffset = ref(0)  // 当前偏移量（已加载的数量）
const hasMore = ref(true)      // 是否还有更多数据
const pageSize = 8             // 每次加载8个商品

// 获取随机商品（排除自己发布的）
const getRandomGoods = async (isLoadMore = false) => {
  if (!isLoadMore) {
    // 首次加载：重置状态
    loading.value = true
    currentOffset.value = 0
    goodsList.value = []
    hasMore.value = true
  } else {
    // 加载更多
    loadingMore.value = true
  }
  
  try {
    // 获取当前用户ID
    const currentUserId = userStore.userInfo?.id
    
    // 构建请求URL，传入当前用户ID和偏移量
    let url = `/goods/random/${pageSize}?offset=${currentOffset.value}`
    if (currentUserId) {
      url += `&current_user_id=${currentUserId}`
    }
    
    const response = await request({
      url: url,
      method: 'get'
    })
    
    if (response.code === 1) {
      // 处理新获取的商品数据
      const newGoods = (response.data || []).map(item => ({
        ...item,
        goods_state: item.goods_state !== undefined ? Number(item.goods_state) : 0
      }))
      
      if (isLoadMore) {
        // 加载更多：追加到现有列表
        goodsList.value.push(...newGoods)
      } else {
        // 首次加载：直接替换
        goodsList.value = newGoods
      }
      
      // 更新是否还有更多数据
      hasMore.value = response.has_more !== false && newGoods.length === pageSize
      
      // 更新偏移量（已加载的商品数量）
      if (newGoods.length > 0) {
        currentOffset.value += newGoods.length
      }
      
      console.log(`加载了 ${newGoods.length} 个商品，总共 ${goodsList.value.length} 个商品，还有更多: ${hasMore.value}`)
      
      // 如果没有加载到任何商品，说明已经到底了
      if (newGoods.length === 0) {
        hasMore.value = false
        if (isLoadMore) {
          ElMessage.info('没有更多商品了')
        }
      }
    } else {
      ElMessage.error(response.message || '获取商品失败')
      if (isLoadMore) {
        hasMore.value = false
      }
    }
  } catch (error) {
    console.error('获取商品失败:', error)
    ElMessage.error('获取商品失败，请重试')
    if (isLoadMore) {
      hasMore.value = false
    }
  } finally {
    loading.value = false
    loadingMore.value = false
  }
}

// 加载更多
const loadMore = () => {
  if (loadingMore.value || !hasMore.value) return
  getRandomGoods(true)
}

// 处理卡片点击事件
const handleCardClick = (item) => {
  if (item.goods_state === 1) {
    // 已售空商品，弹出提示
    ElMessage.warning({
      message: '该商品已售罄',
      duration: 2000,
      showClose: true
    })
  } else {
    // 在售商品，跳转到详情页
    goToDetail(item.id)
  }
}

// 获取完整图片URL
const getImageUrl = (url) => {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return `${imageBaseUrl}${url}`
}

// 获取卖家头像
const getSellerAvatar = (avatar) => {
  if (avatar && avatar !== 'None' && avatar !== 'null') {
    return getImageUrl(avatar)
  }
  // 默认头像，使用首字母
  return null
}

// 跳转到商品详情
const goToDetail = (goodsId) => {
  router.push(`/goodsxingxi?id=${goodsId}`)
}

// 格式化价格
const formatPrice = (price) => {
  return Number(price).toFixed(2)
}

// 判断是否是自己的商品
const isOwnGoods = (sellerId) => {
  return userStore.userInfo?.id === sellerId
}

onMounted(() => {
  getRandomGoods(false)
})
</script>

<style scoped>
.home-container {
  max-width: 1200px;
  margin: 0 auto;
}

.section-header {
  text-align: center;
  margin-bottom: 30px;
  position: relative;
}

.section-header .title {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  background: linear-gradient(135deg, #409eff, #36cfc9);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.section-header .subtitle {
  font-size: 14px;
  color: #909399;
  margin-left: 10px;
  letter-spacing: 2px;
}

.section-header .count {
  font-size: 12px;
  color: #909399;
  margin-left: 10px;
  font-weight: normal;
}

/* 商品网格布局 */
.goods-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  padding: 20px 0;
}

/* 无商品提示 */
.no-goods {
  grid-column: 1 / -1;
  padding: 50px 0;
}

/* 商品卡片 */
.goods-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  border: 1px solid #ebeef5;
  position: relative;
}

.goods-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
  border-color: #409eff;
}

/* 已售罄商品样式 */
.goods-card.sold-out {
  opacity: 0.7;
  filter: grayscale(40%);
  cursor: not-allowed;
  background-color: #f5f7fa;
}

.goods-card.sold-out:hover {
  transform: none;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  border-color: #ebeef5;
}

.goods-card.sold-out .goods-image :deep(.el-image__inner) {
  filter: grayscale(80%);
}

.goods-card.sold-out .goods-name,
.goods-card.sold-out .seller-name {
  color: #909399;
}

.goods-card.sold-out .goods-price.sold-out-price {
  color: #909399;
  text-decoration: line-through;
}

/* 已售罄标记 */
.sold-out-badge {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 10;
}

.sold-out-badge .el-tag {
  font-weight: bold;
  box-shadow: 0 2px 8px rgba(245, 108, 108, 0.3);
}

/* 商品图片 */
.goods-image {
  width: 100%;
  aspect-ratio: 1;
  overflow: hidden;
  background-color: #f5f7fa;
}

.goods-image :deep(.el-image) {
  width: 100%;
  height: 100%;
}

.goods-image :deep(.el-image__inner) {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s;
}

.goods-card:not(.sold-out):hover .goods-image :deep(.el-image__inner) {
  transform: scale(1.1);
}

.image-error {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #909399;
  background-color: #f5f7fa;
}

.image-error .el-icon {
  font-size: 32px;
  margin-bottom: 8px;
}

.image-error span {
  font-size: 12px;
}

/* 商品信息 */
.goods-info {
  padding: 12px;
}

.goods-name {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.goods-price {
  margin: 0 0 12px 0;
  font-size: 18px;
  font-weight: bold;
  color: #f56c6c;
}

/* 卖家信息 */
.seller-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-top: 8px;
  border-top: 1px solid #ebeef5;
}

.seller-avatar {
  border: 1px solid #e4e7ed;
}

.seller-name {
  font-size: 12px;
  color: #606266;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

/* 加载更多区域 */
.load-more {
  text-align: center;
  margin-top: 30px;
  padding: 20px 0;
}

.no-more {
  color: #909399;
  font-size: 14px;
}

.no-more-text {
  color: #909399;
}

/* 响应式设计 */
@media (max-width: 992px) {
  .goods-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .goods-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
  }
  
  .section-header .title {
    font-size: 22px;
  }
  
  .section-header .subtitle {
    font-size: 12px;
  }
}

@media (max-width: 480px) {
  .goods-grid {
    grid-template-columns: 1fr;
  }
}
</style>