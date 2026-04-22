<template>
  <div class="search-goods-container">
    <!-- 搜索结果列表 -->
    <div class="search-results" v-loading="searching">
      <!-- 加载中状态 -->
      <div v-if="searching" class="loading-state">
        <el-skeleton :rows="3" animated />
      </div>
      
      <!-- 搜索结果为空 -->
      <el-empty 
        v-else-if="searched && goodsList.length === 0" 
        :description="`没有找到与“${searchKeyword}”相关的商品`"
      >
        <el-button type="primary" @click="handleBack">返回商品列表</el-button>
      </el-empty>
      
      <!-- 搜索结果列表 -->
      <div v-else-if="goodsList.length > 0" class="goods-grid">
        <el-card 
          v-for="item in goodsList" 
          :key="item.id" 
          class="goods-card"
          :class="{ 'sold-out': item.goods_state === 1 }"
          shadow="hover"
          @click="handleCardClick(item)"
        >
          <!-- 已售罄标记 -->
          <div v-if="item.goods_state === 1" class="sold-out-badge">
            <el-tag type="danger" effect="dark" size="small">已售罄</el-tag>
          </div>

          <div class="goods-image">
            <el-image
              :src="getImageUrl(item.goods_url)"
              fit="cover"
              :preview-src-list="[getImageUrl(item.goods_url)]"
              preview-teleported
            >
              <template #error>
                <div class="image-error">
                  <el-icon><Picture /></el-icon>
                </div>
              </template>
            </el-image>
          </div>
          
          <div class="goods-info">
            <h3 class="goods-name">{{ item.goods_name }}</h3>
            <p class="goods-intro">{{ item.goods_intro || '暂无描述' }}</p>
            
            <div class="goods-price" :class="{ 'sold-out-price': item.goods_state === 1 }">
              ¥ {{ formatPrice(item.goods_price) }}
            </div>
            
            <div class="goods-footer">
              <div class="seller-info">
                <el-avatar 
                  :size="24" 
                  :src="getImageUrl(item.seller?.avatar)"
                >
                  {{ item.seller?.name?.charAt(0) || '商' }}
                </el-avatar>
                <span class="seller-name">{{ item.seller?.name || '未知卖家' }}</span>
              </div>
              
              <div class="goods-time">
                {{ formatDate(item.ctime) }}
              </div>
            </div>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Picture } from '@element-plus/icons-vue'
import request from '@/utils/reques'
import { useUserStore } from '@/stores/userStore'

const props = defineProps({
  initialKeyword: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['back-to-home'])

const router = useRouter()
const userStore = useUserStore()

const imageBaseUrl = 'http://127.0.0.1:8899'

// 搜索相关
const searchKeyword = ref(props.initialKeyword)
const goodsList = ref([])
const searching = ref(false)
const searched = ref(false)

// 获取当前用户ID
const currentUserId = computed(() => {
  return userStore.userInfo?.id
})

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

// 先定义 handleSearch 函数
const handleSearch = async () => {
  const keyword = searchKeyword.value.trim()
  
  if (!keyword) {
    ElMessage.warning('请输入搜索关键词')
    return
  }

  searching.value = true
  searched.value = true

  try {
    console.log('开始搜索关键词:', keyword)
    console.log('当前用户ID:', currentUserId.value)
    
    const response = await request({
      url: '/goods/search',
      method: 'get',
      params: {
        keyword: keyword,
        current_user_id: currentUserId.value
      }
    })

    console.log('搜索响应:', response)

    if (response.code === 1) {
      // 确保 goods_state 是数字类型
      goodsList.value = (response.data || []).map(item => {
        console.log(`商品 ${item.goods_name} 的 goods_state:`, item.goods_state)
        return {
          ...item,
          goods_state: item.goods_state !== undefined ? Number(item.goods_state) : 0
        }
      })
      
      console.log('搜索结果数量:', goodsList.value.length)
      
      if (goodsList.value.length === 0) {
        ElMessage.info(`没有找到与“${keyword}”相关的商品`)
      }
    } else {
      ElMessage.error(response.message || '搜索失败')
    }
  } catch (error) {
    console.error('搜索失败:', error)
    ElMessage.error('搜索失败')
  } finally {
    searching.value = false
  }
}

// 再使用 watch
watch(() => props.initialKeyword, (newVal) => {
  console.log('initialKeyword changed:', newVal)
  if (newVal) {
    searchKeyword.value = newVal
    handleSearch()
  }
}, { immediate: true })

// 处理外部搜索
const handleExternalSearch = (keyword) => {
  console.log('外部搜索:', keyword)
  searchKeyword.value = keyword
  handleSearch()
}

// 清除搜索
const clearSearch = () => {
  console.log('清除搜索')
  searchKeyword.value = ''
  goodsList.value = []
  searched.value = false
}

// 返回主页
const handleBack = () => {
  clearSearch()
  emit('back-to-home')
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
  const date = new Date(dateStr)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

// 跳转到商品详情
const goToDetail = (goodsId) => {
  router.push({
    path: '/goodsxingxi',
    query: { id: goodsId }
  })
}

// 暴露方法给父组件
defineExpose({
  handleExternalSearch,
  clearSearch
})
</script>

<style scoped>
.search-goods-container {
  width: 100%;
}

.search-results {
  min-height: 300px;
}

.loading-state {
  padding: 20px;
}

.goods-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
  padding: 10px 0;
}

.goods-card {
  cursor: pointer;
  transition: all 0.3s;
  border-radius: 12px;
  overflow: hidden;
  position: relative;
}

.goods-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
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

.goods-image {
  width: 100%;
  height: 200px;
  background-color: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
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
  align-items: center;
  justify-content: center;
  color: #909399;
  background-color: #f5f7fa;
}

.image-error .el-icon {
  font-size: 32px;
}

.goods-info {
  padding: 16px;
}

.goods-name {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  line-height: 1.4;
  height: 44px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-clamp: 2;
  box-orient: vertical;
}

.goods-intro {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #606266;
  line-height: 1.5;
  height: 42px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-clamp: 2;
  box-orient: vertical;
}

.goods-price {
  margin-bottom: 12px;
  font-size: 20px;
  font-weight: bold;
  color: #f56c6c;
}

.goods-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 1px solid #e4e7ed;
}

.seller-info {
  display: flex;
  align-items: center;
  gap: 6px;
}

.seller-name {
  font-size: 13px;
  color: #606266;
  max-width: 100px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.goods-time {
  font-size: 12px;
  color: #909399;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .goods-grid {
    grid-template-columns: 1fr;
  }
  
  .goods-footer {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
}
</style>