<template>
  <div class="blog-page">
    <NavBar />
    
    <div class="blog-container">
      <!-- 博客头部 -->
      <div class="blog-header">
        <h1>博客</h1>
        <p>分享技术、记录生活</p>
        <el-button type="primary" @click="$router.push('/blog/write')" v-if="userStore.isLoggedIn">
          <el-icon><Edit /></el-icon>写文章
        </el-button>
      </div>
      
      <el-row :gutter="20">
        <!-- 左侧文章列表 -->
        <el-col :span="18" :xs="24">
          <!-- 筛选栏 -->
          <el-card class="filter-card" shadow="never">
            <div class="filter-bar">
              <el-radio-group v-model="filterParams.status" @change="handleFilterChange">
                <el-radio-button label="published">已发布</el-radio-button>
                <el-radio-button label="draft" v-if="userStore.isLoggedIn">草稿</el-radio-button>
              </el-radio-group>
              
              <el-select 
                v-model="filterParams.category_id" 
                placeholder="全部分类" 
                clearable
                @change="handleFilterChange"
                style="width: 150px"
              >
                <el-option 
                  v-for="cat in categories" 
                  :key="cat.id" 
                  :label="cat.name" 
                  :value="cat.id" 
                />
              </el-select>
              
              <el-input 
                v-model="filterParams.keyword" 
                placeholder="搜索文章..."
                clearable
                @keyup.enter="handleFilterChange"
                style="width: 200px"
              >
                <template #suffix>
                  <el-icon @click="handleFilterChange" style="cursor: pointer"><Search /></el-icon>
                </template>
              </el-input>
            </div>
          </el-card>
          
          <!-- 文章列表 -->
          <div class="article-list">
            <el-card 
              v-for="article in articles" 
              :key="article.id"
              class="article-card"
              shadow="hover"
              @click="$router.push(`/blog/article/${article.id}`)"
            >
              <div class="article-item">
                <el-image 
                  v-if="article.cover_image"
                  :src="article.cover_image"
                  class="article-cover"
                  fit="cover"
                />
                <div class="article-content">
                  <div class="article-header">
                    <h3 class="article-title">{{ article.title }}</h3>
                    <el-tag v-if="article.is_top" type="danger" size="small">置顶</el-tag>
                  </div>
                  <p class="article-summary">{{ article.summary }}</p>
                  <div class="article-meta">
                    <span class="meta-item">
                      <el-avatar :size="20" :src="article.author?.avatar" />
                      {{ article.author?.nickname || article.author?.username }}
                    </span>
                    <span class="meta-item">
                      <el-icon><Calendar /></el-icon>
                      {{ formatDate(article.published_at || article.created_at) }}
                    </span>
                    <span class="meta-item" v-if="article.category">
                      <el-icon><Folder /></el-icon>
                      {{ article.category.name }}
                    </span>
                    <span class="meta-item">
                      <el-icon><View /></el-icon>
                      {{ article.view_count }}
                    </span>
                    <span class="meta-item">
                      <el-icon><ChatDotSquare /></el-icon>
                      {{ article.comment_count }}
                    </span>
                    <span class="meta-item">
                      <el-icon><Pointer /></el-icon>
                      {{ article.like_count }}
                    </span>
                  </div>
                  <div class="article-tags" v-if="article.tags && article.tags.length">
                    <el-tag 
                      v-for="tag in article.tags" 
                      :key="tag.id" 
                      size="small"
                      effect="plain"
                    >
                      {{ tag.name }}
                    </el-tag>
                  </div>
                </div>
              </div>
            </el-card>
          </div>
          
          <!-- 空状态 -->
          <el-empty v-if="!loading && articles.length === 0" description="暂无文章" />
          
          <!-- 分页 -->
          <div class="pagination-container" v-if="pagination.total > 0">
            <el-pagination
              v-model:current-page="pagination.page"
              v-model:page-size="pagination.per_page"
              :total="pagination.total"
              :page-sizes="[10, 20, 50]"
              layout="total, sizes, prev, pager, next"
              @size-change="handleSizeChange"
              @current-change="handlePageChange"
            />
          </div>
        </el-col>
        
        <!-- 右侧侧边栏 -->
        <el-col :span="6" :xs="24">
          <!-- 统计卡片 -->
          <el-card class="sidebar-card">
            <template #header>博客统计</template>
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-value">{{ stats.article_count || 0 }}</div>
                <div class="stat-label">文章</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ stats.category_count || 0 }}</div>
                <div class="stat-label">分类</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ stats.tag_count || 0 }}</div>
                <div class="stat-label">标签</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ stats.comment_count || 0 }}</div>
                <div class="stat-label">评论</div>
              </div>
            </div>
          </el-card>
          
          <!-- 分类列表 -->
          <el-card class="sidebar-card">
            <template #header>分类</template>
            <div class="category-list">
              <div 
                v-for="cat in categories" 
                :key="cat.id"
                class="category-item"
                @click="filterParams.category_id = cat.id; handleFilterChange()"
              >
                <span>{{ cat.name }}</span>
                <el-tag size="small" type="info">{{ cat.article_count }}</el-tag>
              </div>
            </div>
          </el-card>
          
          <!-- 热门文章 -->
          <el-card class="sidebar-card" v-if="stats.hot_articles?.length">
            <template #header>热门文章</template>
            <div class="hot-article-list">
              <div 
                v-for="(article, index) in stats.hot_articles" 
                :key="article.id"
                class="hot-article-item"
                @click="$router.push(`/blog/article/${article.id}`)"
              >
                <span class="hot-index" :class="{ 'top': index < 3 }">{{ index + 1 }}</span>
                <span class="hot-title">{{ article.title }}</span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Edit, Search, Calendar, Folder, View, ChatDotSquare, Pointer } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import request from '@/utils/request'
import NavBar from '@/components/NavBar.vue'

const userStore = useUserStore()

// 数据
const articles = ref([])
const categories = ref([])
const stats = ref({})
const loading = ref(false)

// 筛选参数
const filterParams = reactive({
  page: 1,
  per_page: 10,
  status: 'published',
  category_id: null,
  keyword: ''
})

// 分页
const pagination = reactive({
  page: 1,
  per_page: 10,
  total: 0,
  pages: 0
})

// 获取文章列表
const fetchArticles = async () => {
  loading.value = true
  try {
    const params = {
      page: filterParams.page,
      per_page: filterParams.per_page,
      status: filterParams.status
    }
    if (filterParams.category_id) params.category_id = filterParams.category_id
    if (filterParams.keyword) params.keyword = filterParams.keyword
    
    const res = await request.get('/api/blog/articles', { params })
    articles.value = res.data.articles
    Object.assign(pagination, res.data.pagination)
  } catch (error) {
    console.error('获取文章失败:', error)
  } finally {
    loading.value = false
  }
}

// 获取分类列表
const fetchCategories = async () => {
  try {
    const res = await request.get('/api/blog/categories')
    categories.value = res.data.categories
  } catch (error) {
    console.error('获取分类失败:', error)
  }
}

// 获取统计信息
const fetchStats = async () => {
  try {
    const res = await request.get('/api/blog/stats')
    stats.value = res.data.stats
  } catch (error) {
    console.error('获取统计失败:', error)
  }
}

// 筛选变化
const handleFilterChange = () => {
  filterParams.page = 1
  fetchArticles()
}

// 分页变化
const handlePageChange = (page) => {
  filterParams.page = page
  fetchArticles()
}

const handleSizeChange = (size) => {
  filterParams.per_page = size
  filterParams.page = 1
  fetchArticles()
}

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

onMounted(() => {
  fetchArticles()
  fetchCategories()
  fetchStats()
})
</script>

<style scoped>
.blog-page {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.blog-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.blog-header {
  text-align: center;
  padding: 40px 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  color: white;
  margin-bottom: 20px;
}

.blog-header h1 {
  font-size: 36px;
  margin-bottom: 10px;
}

.blog-header p {
  font-size: 16px;
  margin-bottom: 20px;
  opacity: 0.9;
}

.filter-card {
  margin-bottom: 20px;
}

.filter-bar {
  display: flex;
  gap: 15px;
  align-items: center;
  flex-wrap: wrap;
}

.article-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.article-card {
  cursor: pointer;
  transition: all 0.3s;
}

.article-card:hover {
  transform: translateY(-2px);
}

.article-item {
  display: flex;
  gap: 15px;
}

.article-cover {
  width: 200px;
  height: 120px;
  border-radius: 8px;
  flex-shrink: 0;
}

.article-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.article-header {
  display: flex;
  align-items: center;
  gap: 10px;
}

.article-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.article-summary {
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.article-meta {
  display: flex;
  gap: 15px;
  align-items: center;
  flex-wrap: wrap;
  font-size: 13px;
  color: #909399;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.article-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.pagination-container {
  margin-top: 30px;
  display: flex;
  justify-content: center;
}

.sidebar-card {
  margin-bottom: 20px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
}

.stat-item {
  text-align: center;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #409EFF;
}

.stat-label {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}

.category-list {
  display: flex;
  flex-direction: column;
}

.category-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #ebeef5;
  cursor: pointer;
  transition: color 0.3s;
}

.category-item:hover {
  color: #409EFF;
}

.category-item:last-child {
  border-bottom: none;
}

.hot-article-list {
  display: flex;
  flex-direction: column;
}

.hot-article-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 0;
  cursor: pointer;
  border-bottom: 1px solid #ebeef5;
}

.hot-article-item:hover {
  color: #409EFF;
}

.hot-article-item:last-child {
  border-bottom: none;
}

.hot-index {
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #e0e0e0;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
}

.hot-index.top {
  background: #ff6b6b;
  color: white;
}

.hot-title {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 14px;
}

@media (max-width: 768px) {
  .article-item {
    flex-direction: column;
  }
  
  .article-cover {
    width: 100%;
    height: 180px;
  }
  
  .filter-bar {
    flex-direction: column;
    align-items: stretch;
  }
  
  .filter-bar > * {
    width: 100% !important;
  }
}
</style>
