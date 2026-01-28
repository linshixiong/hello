<template>
  <div class="article-detail-page">
    <NavBar />
    
    <div class="article-container">
      <el-row :gutter="20">
        <!-- 左侧文章主体 -->
        <el-col :span="18" :xs="24">
          <el-card class="article-card" v-loading="loading">
            <template #header v-if="article.id">
              <div class="article-header">
                <h1 class="article-title">{{ article.title }}</h1>
                <div class="article-meta">
                  <span class="meta-item">
                    <el-avatar :size="24" :src="article.author?.avatar" />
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
                </div>
                <div class="article-tags" v-if="article.tags?.length">
                  <el-tag 
                    v-for="tag in article.tags" 
                    :key="tag.id"
                    effect="plain"
                    size="small"
                  >
                    {{ tag.name }}
                  </el-tag>
                </div>
              </div>
            </template>
            
            <div class="article-body" v-html="renderedContent"></div>
            
            <!-- 文章底部操作 -->
            <div class="article-footer" v-if="article.id">
              <div class="action-buttons">
                <el-button 
                  :type="article.is_liked ? 'primary' : 'default'"
                  @click="handleLike"
                  :loading="likeLoading"
                >
                  <el-icon><Pointer /></el-icon>
                  {{ article.is_liked ? '已点赞' : '点赞' }} {{ article.like_count }}
                </el-button>
                
                <el-button @click="scrollToComments">
                  <el-icon><ChatDotSquare /></el-icon>
                  评论 {{ article.comment_count }}
                </el-button>
                
                <el-button v-if="isAuthor" @click="$router.push(`/blog/edit/${article.id}`)">
                  <el-icon><Edit /></el-icon>
                  编辑
                </el-button>
                
                <el-button v-if="isAuthor" type="danger" plain @click="handleDelete">
                  <el-icon><Delete /></el-icon>
                  删除
                </el-button>
              </div>
            </div>
          </el-card>
          
          <!-- 评论区域 -->
          <el-card id="comments" class="comment-card" v-if="article.id">
            <template #header>
              <div class="comment-header">
                <span>评论 ({{ article.comment_count }})</span>
              </div>
            </template>
            
            <!-- 发表评论 -->
            <div class="comment-form" v-if="userStore.isLoggedIn">
              <el-input
                v-model="commentContent"
                type="textarea"
                :rows="3"
                placeholder="写下你的评论..."
                maxlength="500"
                show-word-limit
              />
              <div class="comment-actions">
                <el-button type="primary" @click="submitComment" :loading="commentLoading">
                  发表评论
                </el-button>
              </div>
            </div>
            
            <div v-else class="login-tip">
              <el-button type="primary" link @click="$router.push('/login')">
                登录后可发表评论
              </el-button>
            </div>
            
            <!-- 评论列表 -->
            <div class="comment-list">
              <div 
                v-for="comment in comments" 
                :key="comment.id"
                class="comment-item"
              >
                <div class="comment-main">
                  <el-avatar :size="40" :src="comment.author?.avatar" />
                  <div class="comment-content">
                    <div class="comment-author">
                      {{ comment.author?.nickname || comment.author?.username }}
                      <span v-if="comment.reply_to" class="reply-to">
                        回复 {{ comment.reply_to.nickname || comment.reply_to.username }}
                      </span>
                    </div>
                    <div class="comment-text">{{ comment.content }}</div>
                    <div class="comment-time">
                      {{ formatDate(comment.created_at) }}
                      <el-button 
                        v-if="userStore.isLoggedIn && !comment.is_deleted"
                        type="primary" 
                        link 
                        size="small"
                        @click="replyTo(comment)"
                      >
                        回复
                      </el-button>
                      <el-button 
                        v-if="comment.author?.id === userStore.user?.id && !comment.is_deleted"
                        type="danger" 
                        link 
                        size="small"
                        @click="deleteComment(comment.id)"
                      >
                        删除
                      </el-button>
                    </div>
                  </div>
                </div>
                
                <!-- 回复列表 -->
                <div v-if="comment.replies?.length" class="reply-list">
                  <div 
                    v-for="reply in comment.replies" 
                    :key="reply.id"
                    class="reply-item"
                  >
                    <el-avatar :size="32" :src="reply.author?.avatar" />
                    <div class="reply-content">
                      <div class="reply-author">
                        {{ reply.author?.nickname || reply.author?.username }}
                        <span v-if="reply.reply_to" class="reply-to">
                          回复 {{ reply.reply_to.nickname || reply.reply_to.username }}
                        </span>
                      </div>
                      <div class="reply-text">{{ reply.content }}</div>
                      <div class="reply-time">
                        {{ formatDate(reply.created_at) }}
                        <el-button 
                          v-if="reply.author?.id === userStore.user?.id && !reply.is_deleted"
                          type="danger" 
                          link 
                          size="small"
                          @click="deleteComment(reply.id)"
                        >
                          删除
                        </el-button>
                      </div>
                    </div>
                  </div>
                </div>
                
                <!-- 回复表单 -->
                <div v-if="replyingTo === comment.id" class="reply-form">
                  <el-input
                    v-model="replyContent"
                    type="textarea"
                    :rows="2"
                    :placeholder="`回复 ${comment.author?.nickname || comment.author?.username}...`"
                    maxlength="500"
                    show-word-limit
                  />
                  <div class="reply-actions">
                    <el-button @click="cancelReply">取消</el-button>
                    <el-button type="primary" @click="submitReply" :loading="replyLoading">
                      发表回复
                    </el-button>
                  </div>
                </div>
              </div>
            </div>
            
            <el-empty v-if="!comments.length" description="暂无评论，快来抢沙发吧！" />
          </el-card>
        </el-col>
        
        <!-- 右侧侧边栏 -->
        <el-col :span="6" :xs="24">
          <!-- 作者信息 -->
          <el-card class="sidebar-card" v-if="article.author">
            <div class="author-info">
              <el-avatar :size="60" :src="article.author.avatar" />
              <h4>{{ article.author.nickname || article.author.username }}</h4>
              <p v-if="article.author.bio" class="author-bio">{{ article.author.bio }}</p>
              <el-button type="primary" plain @click="$router.push(`/blog?author_id=${article.author.id}`)">
                查看TA的文章
              </el-button>
            </div>
          </el-card>
          
          <!-- 目录（可选） -->
          <el-card class="sidebar-card sticky" v-if="article.id">
            <template #header>导航</template>
            <div class="article-nav">
              <div class="nav-item" @click="scrollToTop">
                <el-icon><ArrowUp /></el-icon> 返回顶部
              </div>
              <div class="nav-item" @click="scrollToComments">
                <el-icon><ChatDotSquare /></el-icon> 查看评论
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Calendar, Folder, View, ChatDotSquare, Pointer, Edit, Delete, ArrowUp } from '@element-plus/icons-vue'
import { marked } from 'marked'
import hljs from 'highlight.js'
import 'highlight.js/styles/github.css'
import { useUserStore } from '@/stores/user'
import request from '@/utils/request'
import NavBar from '@/components/NavBar.vue'

// 配置 marked 使用 highlight.js 进行代码高亮
marked.setOptions({
  highlight: function(code, lang) {
    const language = hljs.getLanguage(lang) ? lang : 'plaintext'
    return hljs.highlight(code, { language }).value
  },
  langPrefix: 'hljs language-',
  breaks: true,
  gfm: true
})

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const article = ref({})
const comments = ref([])
const loading = ref(false)
const likeLoading = ref(false)
const commentLoading = ref(false)
const commentContent = ref('')
const replyingTo = ref(null)
const replyContent = ref('')
const replyLoading = ref(false)

// 判断是否作者
const isAuthor = computed(() => {
  return userStore.user?.id === article.value.author?.id
})

// 渲染 Markdown 内容
const renderedContent = computed(() => {
  if (!article.value.content) return ''
  return marked(article.value.content)
})

// 获取文章详情
const fetchArticle = async () => {
  loading.value = true
  try {
    const res = await request.get(`/api/blog/articles/${route.params.id}`)
    article.value = res.data.article
  } catch (error) {
    console.error('获取文章失败:', error)
  } finally {
    loading.value = false
  }
}

// 获取评论列表
const fetchComments = async () => {
  try {
    const res = await request.get(`/api/blog/articles/${route.params.id}/comments`)
    comments.value = res.data.comments
  } catch (error) {
    console.error('获取评论失败:', error)
  }
}

// 点赞
const handleLike = async () => {
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }
  
  likeLoading.value = true
  try {
    const res = await request.post(`/api/blog/articles/${article.value.id}/like`)
    article.value.is_liked = res.data.is_liked
    article.value.like_count = res.data.like_count
    ElMessage.success(res.data.message)
  } finally {
    likeLoading.value = false
  }
}

// 删除文章
const handleDelete = async () => {
  try {
    await ElMessageBox.confirm('确定要删除这篇文章吗？', '提示', {
      type: 'warning'
    })
    await request.delete(`/api/blog/articles/${article.value.id}`)
    ElMessage.success('删除成功')
    router.push('/blog')
  } catch (error) {
    // 取消删除
  }
}

// 发表评论
const submitComment = async () => {
  if (!commentContent.value.trim()) {
    ElMessage.warning('评论内容不能为空')
    return
  }
  
  commentLoading.value = true
  try {
    await request.post(`/api/blog/articles/${article.value.id}/comments`, {
      content: commentContent.value
    })
    ElMessage.success('评论成功')
    commentContent.value = ''
    fetchComments()
    article.value.comment_count++
  } finally {
    commentLoading.value = false
  }
}

// 回复评论
const replyTo = (comment) => {
  replyingTo.value = comment.id
  replyContent.value = ''
}

const cancelReply = () => {
  replyingTo.value = null
  replyContent.value = ''
}

const submitReply = async () => {
  if (!replyContent.value.trim()) {
    ElMessage.warning('回复内容不能为空')
    return
  }
  
  replyLoading.value = true
  try {
    const parentComment = comments.value.find(c => c.id === replyingTo.value)
    await request.post(`/api/blog/articles/${article.value.id}/comments`, {
      content: replyContent.value,
      parent_id: replyingTo.value,
      reply_to_user_id: parentComment?.author?.id
    })
    ElMessage.success('回复成功')
    replyContent.value = ''
    replyingTo.value = null
    fetchComments()
    article.value.comment_count++
  } finally {
    replyLoading.value = false
  }
}

// 删除评论
const deleteComment = async (commentId) => {
  try {
    await ElMessageBox.confirm('确定要删除这条评论吗？', '提示', {
      type: 'warning'
    })
    await request.delete(`/api/blog/comments/${commentId}`)
    ElMessage.success('删除成功')
    fetchComments()
    article.value.comment_count--
  } catch (error) {
    // 取消删除
  }
}

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// 滚动到评论
const scrollToComments = () => {
  const el = document.getElementById('comments')
  if (el) {
    el.scrollIntoView({ behavior: 'smooth' })
  }
}

const scrollToTop = () => {
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

onMounted(() => {
  fetchArticle()
  fetchComments()
})
</script>

<style scoped>
.article-detail-page {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.article-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.article-card {
  margin-bottom: 20px;
}

.article-header {
  text-align: center;
  padding: 20px 0;
}

.article-title {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 15px;
  line-height: 1.4;
}

.article-meta {
  display: flex;
  justify-content: center;
  gap: 20px;
  flex-wrap: wrap;
  color: #909399;
  font-size: 14px;
  margin-bottom: 15px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 5px;
}

.article-tags {
  display: flex;
  justify-content: center;
  gap: 8px;
  flex-wrap: wrap;
}

/* Markdown 内容样式 */
.article-body {
  font-size: 16px;
  line-height: 1.8;
  color: #333;
  padding: 20px 0;
  min-height: 300px;
}

.article-body :deep(h1) {
  font-size: 28px;
  font-weight: 600;
  margin: 30px 0 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid #e1e4e8;
}

.article-body :deep(h2) {
  font-size: 24px;
  font-weight: 600;
  margin: 25px 0 15px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e1e4e8;
}

.article-body :deep(h3) {
  font-size: 20px;
  font-weight: 600;
  margin: 20px 0 10px;
}

.article-body :deep(h4), .article-body :deep(h5), .article-body :deep(h6) {
  font-size: 18px;
  font-weight: 600;
  margin: 15px 0 10px;
}

.article-body :deep(p) {
  margin: 15px 0;
  line-height: 1.8;
}

.article-body :deep(ul), .article-body :deep(ol) {
  margin: 15px 0;
  padding-left: 30px;
}

.article-body :deep(li) {
  margin: 8px 0;
}

.article-body :deep(pre) {
  background-color: #f6f8fa;
  border-radius: 6px;
  padding: 16px;
  overflow-x: auto;
  margin: 15px 0;
}

.article-body :deep(code) {
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, Courier, monospace;
  font-size: 14px;
}

.article-body :deep(pre code) {
  display: block;
  padding: 0;
  background: none;
  color: #24292e;
  line-height: 1.6;
}

.article-body :deep(:not(pre) > code) {
  background-color: rgba(175, 184, 193, 0.2);
  padding: 2px 6px;
  border-radius: 3px;
  font-size: 85%;
}

.article-body :deep(blockquote) {
  border-left: 4px solid #dfe2e5;
  padding: 0 16px;
  margin: 15px 0;
  color: #6a737d;
}

.article-body :deep(a) {
  color: #0366d6;
  text-decoration: none;
}

.article-body :deep(a:hover) {
  text-decoration: underline;
}

.article-body :deep(table) {
  border-collapse: collapse;
  width: 100%;
  margin: 15px 0;
}

.article-body :deep(th), .article-body :deep(td) {
  border: 1px solid #dfe2e5;
  padding: 8px 12px;
  text-align: left;
}

.article-body :deep(th) {
  background-color: #f6f8fa;
  font-weight: 600;
}

.article-body :deep(tr:nth-child(2n)) {
  background-color: #f6f8fa;
}

.article-body :deep(img) {
  max-width: 100%;
  height: auto;
  border-radius: 6px;
  margin: 15px 0;
}

.article-body :deep(hr) {
  border: none;
  border-top: 1px solid #e1e4e8;
  margin: 25px 0;
}

.article-footer {
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}

.action-buttons {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  justify-content: center;
}

.comment-card {
  margin-bottom: 20px;
}

.comment-header {
  font-weight: 600;
}

.comment-form {
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid #ebeef5;
}

.comment-actions {
  margin-top: 10px;
  text-align: right;
}

.login-tip {
  text-align: center;
  padding: 30px 0;
  border-bottom: 1px solid #ebeef5;
}

.comment-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.comment-item {
  padding-bottom: 20px;
  border-bottom: 1px solid #ebeef5;
}

.comment-item:last-child {
  border-bottom: none;
}

.comment-main {
  display: flex;
  gap: 15px;
}

.comment-content {
  flex: 1;
}

.comment-author {
  font-weight: 600;
  color: #303133;
  margin-bottom: 5px;
}

.reply-to {
  font-weight: normal;
  color: #909399;
  font-size: 13px;
}

.comment-text {
  color: #606266;
  line-height: 1.6;
  margin-bottom: 10px;
}

.comment-time {
  font-size: 12px;
  color: #909399;
  display: flex;
  gap: 10px;
  align-items: center;
}

.reply-list {
  margin-top: 15px;
  margin-left: 55px;
  padding-left: 15px;
  border-left: 2px solid #e4e7ed;
}

.reply-item {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
}

.reply-content {
  flex: 1;
}

.reply-author {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 3px;
}

.reply-text {
  font-size: 14px;
  color: #606266;
  margin-bottom: 5px;
}

.reply-time {
  font-size: 12px;
  color: #909399;
  display: flex;
  gap: 10px;
  align-items: center;
}

.reply-form {
  margin-top: 15px;
  margin-left: 55px;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 8px;
}

.reply-actions {
  margin-top: 10px;
  text-align: right;
}

.sidebar-card {
  margin-bottom: 20px;
}

.sidebar-card.sticky {
  position: sticky;
  top: 80px;
}

.author-info {
  text-align: center;
  padding: 10px;
}

.author-info h4 {
  margin: 10px 0;
  color: #303133;
}

.author-bio {
  color: #606266;
  font-size: 14px;
  margin-bottom: 15px;
  line-height: 1.5;
}

.article-nav {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px;
  cursor: pointer;
  border-radius: 4px;
  transition: background-color 0.3s;
  color: #606266;
}

.nav-item:hover {
  background-color: #f5f7fa;
  color: #409EFF;
}

@media (max-width: 768px) {
  .article-title {
    font-size: 22px;
  }
  
  .article-meta {
    gap: 10px;
  }
  
  .reply-list {
    margin-left: 20px;
  }
  
  .reply-form {
    margin-left: 20px;
  }
}
</style>
