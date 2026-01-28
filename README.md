# 用户管理系统 + 博客平台

一个基于 Flask + Vue 3 的全栈应用，包含用户管理、博客发布、评论互动等功能。

---

## 目录

- [功能特性](#功能特性)
- [技术架构](#技术架构)
  - [后端技术方案](#后端技术方案)
  - [前端技术方案](#前端技术方案)
  - [数据库设计](#数据库设计)
- [项目结构](#项目结构)
- [快速开始](#快速开始)
- [API 文档](#api-文档)
- [部署方案](#部署方案)

---

## 功能特性

### 用户管理模块
| 功能 | 说明 |
|------|------|
| 用户注册 | 用户名、邮箱、密码注册，支持邮箱格式验证 |
| 用户登录 | 支持用户名或邮箱登录，JWT Token 认证 |
| 密码找回 | 通过邮件发送重置链接，1小时有效期 |
| 个人资料 | 修改昵称、电话、简介、头像 |
| 账户安全 | 修改密码、修改邮箱（需验证） |

### 博客平台模块
| 功能 | 说明 |
|------|------|
| 文章管理 | 发布、编辑、删除文章，支持 Markdown 格式 |
| 文章分类 | 创建分类、按分类筛选文章 |
| 文章标签 | 多标签支持，灵活标记文章 |
| 评论系统 | 发表评论、回复评论、删除评论 |
| 点赞功能 | 文章点赞/取消点赞，实时统计 |
| 搜索筛选 | 关键词搜索、分类筛选、状态筛选 |

---

## 技术架构

### 后端技术方案

#### 1. Web 框架 - Flask
- **Flask 2.3.3**: Python 轻量级 Web 框架
- 采用应用工厂模式 (`create_app`) 组织代码
- 使用蓝图 (Blueprint) 模块化路由
- RESTful API 设计规范

#### 2. 数据库 - SQLAlchemy + SQLite
- **Flask-SQLAlchemy 3.0.5**: ORM 框架
- **数据库**: SQLite (开发环境) / MySQL (生产环境)
- 模型关系：
  - User 1:N Article (一对多，用户-文章)
  - User 1:N Comment (一对多，用户-评论)
  - Article N:1 Category (多对一，文章-分类)
  - Article N:M Tag (多对多，文章-标签)
  - Article 1:N Comment (一对多，文章-评论)
  - Comment 1:N Comment (自引用，评论-回复)

#### 3. 认证方案 - JWT
- **Flask-JWT-Extended 4.5.2**: JWT 认证
- Token 结构:
  - `access_token`: 访问令牌，有效期 24 小时
  - `refresh_token`: 刷新令牌，有效期 30 天
- Token 存储: 前端 localStorage
- 身份标识: 用户 ID (字符串格式)

#### 4. 跨域处理 - Flask-CORS
- **Flask-CORS 4.0.0**: 跨域资源共享
- 允许来源: `http://localhost:5173`, `http://127.0.0.1:5173`
- 允许方法: GET, POST, PUT, DELETE, OPTIONS
- 允许头部: Authorization, Content-Type

#### 5. 邮件服务 - Flask-Mail
- **Flask-Mail 0.9.1**: SMTP 邮件发送
- 支持 Gmail、QQ邮箱、163邮箱等
- 用于密码找回功能

#### 6. 安全机制
- **Werkzeug**: 密码哈希存储 (PBKDF2)
- **密码强度验证**: 最小 6 位
- **CSRF 防护**: 前端分离架构天然防护
- **SQL 注入防护**: SQLAlchemy ORM 参数化查询

#### 7. 文件处理
- **头像上传**: 支持 JPG、PNG、GIF
- **文件大小限制**: 16MB
- **文件名安全处理**: `secure_filename`

---

### 前端技术方案

#### 1. 框架 - Vue 3
- **Vue 3.3.4**: 渐进式 JavaScript 框架
- **Composition API**: 组合式 API，逻辑复用
- **响应式系统**: `ref`, `reactive`, `computed`

#### 2. 路由管理 - Vue Router
- **Vue Router 4.2.4**: 单页应用路由
- 路由守卫: 认证检查、权限控制
- 路由懒加载: 代码分割优化

#### 3. 状态管理 - Pinia
- **Pinia 2.1.6**: Vue 官方状态管理库
- Store 设计:
  - `userStore`: 用户信息、Token、登录状态
  - 持久化: localStorage 同步

#### 4. UI 组件库 - Element Plus
- **Element Plus 2.3.14**: 桌面端组件库
- 使用组件: 
  - 基础: Button, Input, Card, Layout
  - 表单: Form, Select, Upload, Radio
  - 数据: Table, Pagination, Tag
  - 反馈: Message, MessageBox, Loading

#### 5. HTTP 客户端 - Axios
- **Axios 1.5.0**: HTTP 请求库
- 封装特性:
  - 请求拦截器: 自动添加 JWT Token
  - 响应拦截器: 统一错误处理
  - 基础 URL 配置
  - 超时设置: 30秒

#### 6. Markdown 渲染
- **marked 9.1.6**: Markdown 解析器
- **highlight.js 11.9.0**: 代码高亮
- 支持语法:
  - 标题、段落、列表
  - 代码块（高亮）
  - 表格、引用、链接
  - 图片、分隔线

#### 7. 构建工具 - Vite
- **Vite 4.4.9**: 下一代前端构建工具
- 特性:
  - 快速冷启动
  - 热模块替换 (HMR)
  - 代码分割
  - 代理配置 (API 转发)

---

### 数据库设计

#### 用户表 (users)
```sql
- id: INTEGER PRIMARY KEY
- username: VARCHAR(80) UNIQUE
- email: VARCHAR(120) UNIQUE
- password_hash: VARCHAR(256)
- nickname: VARCHAR(50)
- phone: VARCHAR(20)
- avatar: VARCHAR(255)
- bio: TEXT
- is_active: BOOLEAN DEFAULT 1
- is_verified: BOOLEAN DEFAULT 0
- created_at: DATETIME
- updated_at: DATETIME
- last_login: DATETIME
- reset_token: VARCHAR(100)
- reset_token_expires: DATETIME
```

#### 文章表 (articles)
```sql
- id: INTEGER PRIMARY KEY
- title: VARCHAR(200)
- slug: VARCHAR(200) UNIQUE
- summary: VARCHAR(500)
- content: TEXT
- cover_image: VARCHAR(255)
- author_id: INTEGER FOREIGN KEY
- category_id: INTEGER FOREIGN KEY
- status: VARCHAR(20) DEFAULT 'published'
- is_top: BOOLEAN DEFAULT 0
- view_count: INTEGER DEFAULT 0
- like_count: INTEGER DEFAULT 0
- comment_count: INTEGER DEFAULT 0
- created_at: DATETIME
- updated_at: DATETIME
- published_at: DATETIME
```

#### 分类表 (categories)
```sql
- id: INTEGER PRIMARY KEY
- name: VARCHAR(50) UNIQUE
- slug: VARCHAR(50) UNIQUE
- description: VARCHAR(200)
- created_at: DATETIME
```

#### 标签表 (tags)
```sql
- id: INTEGER PRIMARY KEY
- name: VARCHAR(30) UNIQUE
- slug: VARCHAR(30) UNIQUE
- created_at: DATETIME
```

#### 评论表 (comments)
```sql
- id: INTEGER PRIMARY KEY
- content: TEXT
- author_id: INTEGER FOREIGN KEY
- article_id: INTEGER FOREIGN KEY
- parent_id: INTEGER FOREIGN KEY (自引用)
- reply_to_user_id: INTEGER FOREIGN KEY
- is_deleted: BOOLEAN DEFAULT 0
- created_at: DATETIME
- updated_at: DATETIME
```

#### 文章标签关联表 (article_tags)
```sql
- article_id: INTEGER FOREIGN KEY
- tag_id: INTEGER FOREIGN KEY
- PRIMARY KEY (article_id, tag_id)
```

---

## 项目结构

```
hello/
├── backend/                          # Flask 后端
│   ├── app/
│   │   ├── __init__.py               # 应用工厂、扩展初始化
│   │   ├── models.py                 # 数据模型定义
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── auth.py               # 认证路由 (注册/登录/找回密码)
│   │       ├── user.py               # 用户路由 (资料/头像/密码)
│   │       └── blog.py               # 博客路由 (文章/分类/标签/评论)
│   ├── uploads/                      # 上传文件存储
│   ├── venv/                         # Python 虚拟环境
│   ├── .env                          # 环境变量配置
│   ├── config.py                     # 应用配置类
│   ├── requirements.txt              # Python 依赖
│   └── run.py                        # 应用入口
│
├── frontend/                         # Vue 3 前端
│   ├── src/
│   │   ├── components/
│   │   │   └── NavBar.vue            # 导航栏组件
│   │   ├── views/
│   │   │   ├── blog/                 # 博客模块
│   │   │   │   ├── ArticleList.vue   # 文章列表页
│   │   │   │   ├── ArticleDetail.vue # 文章详情页
│   │   │   │   └── WriteArticle.vue  # 写文章页
│   │   │   ├── Home.vue              # 用户首页
│   │   │   ├── Login.vue             # 登录页
│   │   │   ├── Register.vue          # 注册页
│   │   │   ├── Profile.vue           # 个人资料页
│   │   │   └── Settings.vue          # 账户设置页
│   │   ├── router/
│   │   │   └── index.js              # 路由配置
│   │   ├── stores/
│   │   │   └── user.js               # 用户状态管理
│   │   ├── utils/
│   │   │   └── request.js            # Axios 封装
│   │   ├── App.vue                   # 根组件
│   │   └── main.js                   # 应用入口
│   ├── public/
│   ├── package.json
│   └── vite.config.js                # Vite 配置
│
└── README.md
```

---

## 快速开始

### 环境要求
- Python 3.8+
- Node.js 16+
- npm 8+

### 1. 克隆项目

```bash
git clone <repository-url>
cd hello
```

### 2. 启动后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境 (Windows)
venv\Scripts\activate
# 激活虚拟环境 (Linux/Mac)
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动服务 (开发模式)
python run.py
```

后端服务地址: http://127.0.0.1:5000

### 3. 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务地址: http://localhost:5173

---

## API 文档

### 认证接口

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| POST | /api/auth/register | 用户注册 | 否 |
| POST | /api/auth/login | 用户登录 | 否 |
| POST | /api/auth/refresh | 刷新 Token | 是(Refresh) |
| POST | /api/auth/forgot-password | 请求密码重置 | 否 |
| POST | /api/auth/reset-password | 重置密码 | 否 |
| GET | /api/auth/verify-reset-token | 验证重置令牌 | 否 |

### 用户接口

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| GET | /api/user/profile | 获取用户信息 | 是 |
| PUT | /api/user/profile | 更新用户信息 | 是 |
| PUT | /api/user/email | 更新邮箱 | 是 |
| PUT | /api/user/password | 修改密码 | 是 |
| POST | /api/user/avatar | 上传头像 | 是 |
| GET | /api/user/avatar/:filename | 获取头像 | 否 |
| DELETE | /api/user/avatar | 删除头像 | 是 |

### 博客接口

#### 文章管理
| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| GET | /api/blog/articles | 获取文章列表 | 否 |
| GET | /api/blog/articles/:id | 获取文章详情 | 否 |
| POST | /api/blog/articles | 创建文章 | 是 |
| PUT | /api/blog/articles/:id | 更新文章 | 是 |
| DELETE | /api/blog/articles/:id | 删除文章 | 是 |
| POST | /api/blog/articles/:id/like | 点赞/取消点赞 | 是 |

#### 评论管理
| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| GET | /api/blog/articles/:id/comments | 获取评论列表 | 否 |
| POST | /api/blog/articles/:id/comments | 发表评论 | 是 |
| DELETE | /api/blog/comments/:id | 删除评论 | 是 |

#### 分类标签
| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| GET | /api/blog/categories | 获取分类列表 | 否 |
| POST | /api/blog/categories | 创建分类 | 是 |
| GET | /api/blog/tags | 获取标签列表 | 否 |
| POST | /api/blog/tags | 创建标签 | 是 |
| GET | /api/blog/stats | 获取统计信息 | 否 |

---

## 部署方案

### 后端部署

#### 使用 Gunicorn (推荐)

```bash
# 安装 Gunicorn
pip install gunicorn

# 启动服务 (4 个 worker)
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
```

#### 环境变量配置

```bash
export FLASK_ENV=production
export SECRET_KEY=your-super-secret-key
export JWT_SECRET_KEY=your-jwt-secret-key
export DATABASE_URL=mysql+pymysql://user:password@localhost/dbname
```

### 前端部署

```bash
cd frontend
npm run build
```

构建产物位于 `dist/` 目录，可部署到:
- Nginx
- Apache
- CDN
- 静态托管服务 (Vercel, Netlify)

### Nginx 配置示例

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        root /path/to/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # 后端 API 代理
    location /api {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # 头像文件
    location /uploads {
        alias /path/to/backend/uploads;
    }
}
```

---

## 测试账号

- 用户名: `testuser`
- 密码: `123456`

---

## 技术亮点

1. **前后端分离**: RESTful API + SPA 架构
2. **JWT 认证**: 无状态认证，支持 Token 刷新
3. **Markdown 支持**: 完整的文章编辑体验
4. **代码高亮**: 程序员友好的代码展示
5. **响应式设计**: 适配桌面和移动设备
6. **模块化设计**: 易于扩展和维护

---

## 许可证

MIT License
