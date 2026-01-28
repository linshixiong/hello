<template>
  <div class="write-article-page">
    <NavBar />
    
    <div class="write-container">
      <el-card>
        <template #header>
          <div class="write-header">
            <h2>{{ isEdit ? '编辑文章' : '写文章' }}</h2>
          </div>
        </template>
        
        <el-form :model="form" :rules="rules" ref="formRef" label-position="top">
          <el-row :gutter="20">
            <el-col :span="18" :xs="24">
              <el-form-item label="文章标题" prop="title">
                <el-input 
                  v-model="form.title" 
                  placeholder="请输入文章标题"
                  size="large"
                />
              </el-form-item>
              
              <el-form-item label="文章摘要" prop="summary">
                <el-input 
                  v-model="form.summary" 
                  type="textarea"
                  :rows="2"
                  placeholder="请输入文章摘要（可选，不填写会自动生成）"
                />
              </el-form-item>
              
              <el-form-item label="文章内容" prop="content">
                <div class="markdown-editor">
                  <div class="editor-toolbar">
                    <span class="toolbar-hint">
                      <el-icon><InfoFilled /></el-icon>
                      支持 Markdown 语法：# 标题、**粗体**、*斜体*、```代码块```、> 引用等
                    </span>
                  </div>
                  <el-input 
                    v-model="form.content" 
                    type="textarea"
                    :rows="20"
                    placeholder="请输入文章内容（支持 Markdown 语法）"
                  />
                </div>
              </el-form-item>
            </el-col>
            
            <el-col :span="6" :xs="24">
              <el-form-item label="发布状态" prop="status">
                <el-radio-group v-model="form.status">
                  <el-radio-button label="published">立即发布</el-radio-button>
                  <el-radio-button label="draft">保存草稿</el-radio-button>
                </el-radio-group>
              </el-form-item>
              
              <el-form-item label="文章分类" prop="category_id">
                <el-select v-model="form.category_id" placeholder="选择分类" clearable style="width: 100%">
                  <el-option 
                    v-for="cat in categories" 
                    :key="cat.id" 
                    :label="cat.name" 
                    :value="cat.id" 
                  />
                </el-select>
              </el-form-item>
              
              <el-form-item label="文章标签">
                <el-select 
                  v-model="form.tag_ids" 
                  multiple 
                  placeholder="选择标签"
                  style="width: 100%"
                >
                  <el-option 
                    v-for="tag in tags" 
                    :key="tag.id" 
                    :label="tag.name" 
                    :value="tag.id" 
                  />
                </el-select>
              </el-form-item>
              
              <el-form-item label="封面图片">
                <el-upload
                  class="cover-uploader"
                  action=""
                  :auto-upload="false"
                  :show-file-list="false"
                  :on-change="handleCoverChange"
                  accept="image/*"
                >
                  <img v-if="coverPreview || form.cover_image" :src="coverPreview || form.cover_image" class="cover-preview" />
                  <div v-else class="cover-placeholder">
                    <el-icon size="32"><Plus /></el-icon>
                    <span>点击上传封面</span>
                  </div>
                </el-upload>
                <el-button v-if="coverPreview || form.cover_image" type="danger" link @click="clearCover">
                  移除封面
                </el-button>
              </el-form-item>
              
              <el-form-item label="设置">
                <el-checkbox v-model="form.is_top">置顶文章</el-checkbox>
              </el-form-item>
              
              <el-form-item>
                <el-button type="primary" size="large" @click="submitForm" :loading="submitting" style="width: 100%">
                  {{ isEdit ? '保存修改' : '发布文章' }}
                </el-button>
                <el-button size="large" @click="$router.back()" style="width: 100%; margin-top: 10px; margin-left: 0">
                  取消
                </el-button>
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, InfoFilled } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import request from '@/utils/request'
import NavBar from '@/components/NavBar.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const formRef = ref(null)
const submitting = ref(false)
const categories = ref([])
const tags = ref([])
const coverFile = ref(null)
const coverPreview = ref('')

// 判断是否编辑模式
const isEdit = computed(() => !!route.params.id)

const form = reactive({
  title: '',
  summary: '',
  content: '',
  status: 'published',
  category_id: null,
  tag_ids: [],
  cover_image: '',
  is_top: false
})

const rules = {
  title: [
    { required: true, message: '请输入文章标题', trigger: 'blur' },
    { min: 2, max: 200, message: '标题长度在 2 到 200 个字符', trigger: 'blur' }
  ],
  content: [
    { required: true, message: '请输入文章内容', trigger: 'blur' },
    { min: 10, message: '内容至少 10 个字符', trigger: 'blur' }
  ]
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

// 获取标签列表
const fetchTags = async () => {
  try {
    const res = await request.get('/api/blog/tags')
    tags.value = res.data.tags
  } catch (error) {
    console.error('获取标签失败:', error)
  }
}

// 获取文章详情（编辑模式）
const fetchArticle = async () => {
  if (!isEdit.value) return
  
  try {
    const res = await request.get(`/api/blog/articles/${route.params.id}`)
    const article = res.data.article
    
    form.title = article.title
    form.summary = article.summary || ''
    form.content = article.content
    form.status = article.status
    form.category_id = article.category?.id || null
    form.tag_ids = article.tags?.map(t => t.id) || []
    form.cover_image = article.cover_image || ''
    form.is_top = article.is_top
  } catch (error) {
    ElMessage.error('获取文章失败')
    router.push('/blog')
  }
}

// 处理封面图片选择
const handleCoverChange = (file) => {
  const isJPG = file.raw.type === 'image/jpeg'
  const isPNG = file.raw.type === 'image/png'
  const isLt2M = file.raw.size / 1024 / 1024 < 2

  if (!isJPG && !isPNG) {
    ElMessage.error('封面图片只能是 JPG 或 PNG 格式!')
    return false
  }
  if (!isLt2M) {
    ElMessage.error('封面图片大小不能超过 2MB!')
    return false
  }

  coverFile.value = file.raw
  coverPreview.value = URL.createObjectURL(file.raw)
  return false
}

// 清除封面
const clearCover = () => {
  coverFile.value = null
  coverPreview.value = ''
  form.cover_image = ''
}

// 上传封面
const uploadCover = async () => {
  if (!coverFile.value) return form.cover_image
  
  const formData = new FormData()
  formData.append('cover', coverFile.value)
  
  // 这里应该调用后端上传接口，暂时简化处理
  // 实际项目中需要实现后端封面上传接口
  return ''
}

// 提交表单
const submitForm = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  
  submitting.value = true
  
  try {
    // 如果有新封面，先上传
    if (coverFile.value) {
      // 这里简化处理，实际应该上传封面
      // form.cover_image = await uploadCover()
    }
    
    const data = {
      title: form.title,
      summary: form.summary,
      content: form.content,
      status: form.status,
      category_id: form.category_id,
      tag_ids: form.tag_ids,
      cover_image: form.cover_image,
      is_top: form.is_top
    }
    
    if (isEdit.value) {
      await request.put(`/api/blog/articles/${route.params.id}`, data)
      ElMessage.success('文章更新成功')
    } else {
      await request.post('/api/blog/articles', data)
      ElMessage.success('文章发布成功')
    }
    
    router.push('/blog')
  } catch (error) {
    console.error('提交失败:', error)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchCategories()
  fetchTags()
  fetchArticle()
})
</script>

<style scoped>
.write-article-page {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.write-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.write-header h2 {
  margin: 0;
  color: #303133;
}

.cover-uploader {
  border: 1px dashed #d9d9d9;
  border-radius: 6px;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  width: 100%;
  height: 150px;
}

.cover-uploader:hover {
  border-color: #409EFF;
}

.markdown-editor {
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  overflow: hidden;
}

.markdown-editor :deep(.el-textarea__inner) {
  border: none;
  border-radius: 0;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
  font-size: 14px;
  line-height: 1.6;
}

.editor-toolbar {
  padding: 8px 12px;
  background-color: #f5f7fa;
  border-bottom: 1px solid #dcdfe6;
}

.toolbar-hint {
  font-size: 12px;
  color: #909399;
  display: flex;
  align-items: center;
  gap: 5px;
}

.cover-preview {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.cover-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #8c939d;
  gap: 10px;
}

@media (max-width: 768px) {
  .write-container {
    padding: 10px;
  }
}
</style>
