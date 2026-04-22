<template>
  <div class="goods-products-container">
    <!-- 头部 -->
    <div class="header">
      <h3>我的商品</h3>
      <el-button type="primary" @click="link" :icon="Plus">
        发布新商品
      </el-button>
    </div>

    <!-- 商品列表 -->
    <div class="goods-list" v-loading="loading">
      <!-- 空状态 -->
      <el-empty 
        v-if="!loading && goodsList.length === 0" 
        description="暂无商品，快去发布你的第一个商品吧！"
      >
        <el-button type="primary" @click="link">发布商品</el-button>
      </el-empty>

      <!-- 商品卡片列表 -->
      <el-row :gutter="20" v-else>
        <el-col 
          v-for="item in goodsList" 
          :key="item.id" 
          :xs="24" 
          :sm="12" 
          :md="8" 
          :lg="6"
        >
          <el-card 
            class="goods-card" 
            :class="{ 'sold-out': item.goods_state === 1 }" 
            shadow="hover"
          >
            <!-- 已售出标记 -->
            <div v-if="item.goods_state === 1" class="sold-out-badge">
              <el-tag type="danger" effect="dark" size="large">已售出</el-tag>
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
                    <el-icon><PictureIcon /></el-icon>
                    <span>暂无图片</span>
                  </div>
                </template>
              </el-image>
            </div>

            <!-- 商品信息 -->
            <div class="goods-info">
              <h4 class="goods-name">{{ item.goods_name }}</h4>
              <p class="goods-price">¥ {{ formatPrice(item.goods_price) }}</p>
              <p class="goods-intro">{{ item.goods_intro || '暂无商品介绍' }}</p>
              <div class="goods-meta">
                <span class="goods-time">发布时间：{{ formatDate(item.ctime) }}</span>
                <el-tag 
                  v-if="item.goods_state === 0" 
                  size="small" 
                  type="success" 
                  effect="plain"
                >
                  在售
                </el-tag>
                <el-tag 
                  v-else-if="item.goods_state === 1" 
                  size="small" 
                  type="danger" 
                  effect="plain"
                >
                  已售出
                </el-tag>
              </div>
            </div>

            <!-- 操作按钮 - 只保留删除按钮 -->
            <div class="goods-actions">
              <el-button 
                type="danger" 
                :icon="Delete" 
                size="small" 
                @click="handleDelete(item)"
                style="width: 100%;"
              >
                删除商品
              </el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
//管理用户发布商品页
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/userStore'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete, Picture as PictureIcon, Plus } from '@element-plus/icons-vue'
import request from '@/utils/reques'

const router = useRouter()
const userStore = useUserStore()

// 商品列表数据
const goodsList = ref([])
// 加载状态
const loading = ref(false)
// 图片基础URL
const imageBaseUrl = 'http://127.0.0.1:8899'

// 跳转到发布商品页
const link = () => {
    router.push('/goods')
}

// 获取商品列表
const getGoodsList = async () => {
  if (!userStore.userInfo?.id) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }

  loading.value = true
  try {
    const response = await request({
      url: `/goods/user/${userStore.userInfo.id}`,
      method: 'get'
    })

    if (response.code === 1) {
      // 确保 goods_state 是数字类型
      goodsList.value = (response.data || []).map(item => ({
        ...item,
        goods_state: item.goods_state !== undefined ? Number(item.goods_state) : 0
      }))
      
      console.log('商品列表:', goodsList.value)
    } else {
      ElMessage.error(response.message || '获取商品列表失败')
    }
  } catch (error) {
    console.error('获取商品列表失败:', error)
    ElMessage.error('获取商品列表失败，请重试')
  } finally {
    loading.value = false
  }
}

// 删除商品
const handleDelete = async (goods) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除商品 "${goods.goods_name}" 吗？此操作不可恢复！`,
      '删除商品',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    const response = await request({
      url: `/goods/delete/${goods.id}`,
      method: 'delete'
    })

    if (response.code === 1) {
      ElMessage.success('删除成功')
      // 重新获取列表
      getGoodsList()
    } else {
      ElMessage.error(response.message || '删除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除商品失败:', error)
      ElMessage.error('删除失败，请重试')
    }
  }
}

// 格式化价格显示
const formatPrice = (price) => {
  return Number(price).toFixed(2)
}

// 格式化时间
const formatDate = (dateStr) => {
  if (!dateStr) return '未知'
  return dateStr
}

// 获取完整的图片URL
const getImageUrl = (url) => {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return `${imageBaseUrl}${url}`
}

// 初始化
onMounted(() => {
  getGoodsList()
})
</script>

<style scoped>
.goods-products-container {
  padding: 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header h3 {
  margin: 0;
  font-size: 18px;
  color: #303133;
}

.goods-list {
  min-height: 400px;
}

.goods-card {
  margin-bottom: 20px;
  transition: all 0.3s;
  position: relative;
}

.goods-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

/* 已售出商品样式 */
.goods-card.sold-out {
  opacity: 0.7;
  background-color: #f5f7fa;
  filter: grayscale(30%);
}

.goods-card.sold-out .goods-image {
  opacity: 0.8;
}

.goods-card.sold-out .goods-name,
.goods-card.sold-out .goods-price,
.goods-card.sold-out .goods-intro,
.goods-card.sold-out .goods-time {
  color: #909399;
}

/* 已售出标记 */
.sold-out-badge {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 10;
}

.sold-out-badge .el-tag {
  font-weight: bold;
  transform: rotate(5deg);
  box-shadow: 0 2px 8px rgba(245, 108, 108, 0.3);
}

.goods-image {
  width: 100%;
  height: 160px;
  overflow: hidden;
  border-radius: 4px;
  background-color: #f5f7fa;
  margin-bottom: 12px;
  position: relative;
}

.goods-image :deep(.el-image) {
  width: 100%;
  height: 100%;
}

.goods-image :deep(.el-image__inner) {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s;
}

.goods-card:not(.sold-out) .goods-image:hover :deep(.el-image__inner) {
  transform: scale(1.05);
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

.goods-info {
  margin-bottom: 12px;
}

.goods-name {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.goods-price {
  margin: 0 0 8px 0;
  font-size: 18px;
  font-weight: bold;
  color: #f56c6c;
}

.goods-card.sold-out .goods-price {
  color: #909399;
  text-decoration: line-through;
}

.goods-intro {
  margin: 0 0 8px 0;
  font-size: 13px;
  color: #606266;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  box-orient: vertical;
  line-height: 1.4;
  height: 36px;
}

.goods-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 8px;
}

.goods-time {
  margin: 0;
  font-size: 12px;
  color: #909399;
}

/* 操作按钮 - 删除按钮样式 */
.goods-actions {
  border-top: 1px solid #e4e7ed;
  padding-top: 12px;
}

.goods-actions .el-button {
  width: 100%;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .goods-products-container {
    padding: 10px;
  }
  
  .goods-image {
    height: 140px;
  }
  
  .goods-name {
    font-size: 14px;
  }
  
  .goods-price {
    font-size: 16px;
  }
}

/* 加载状态样式 */
:deep(.el-loading-spinner) {
  top: 50%;
  margin-top: -21px;
  width: 100%;
  text-align: center;
  position: absolute;
}

/* 卡片悬停效果 */
.goods-card :deep(.el-card__body) {
  padding: 16px;
  display: flex;
  flex-direction: column;
  height: 100%;
}
</style>