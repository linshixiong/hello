from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
import secrets


class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    
    # 用户信息字段
    nickname = db.Column(db.String(50), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    avatar = db.Column(db.String(255), nullable=True)
    bio = db.Column(db.Text, nullable=True)
    
    # 账户状态
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    
    # 密码重置
    reset_token = db.Column(db.String(100), unique=True, nullable=True)
    reset_token_expires = db.Column(db.DateTime, nullable=True)
    
    # 关联关系
    articles = db.relationship('Article', backref='author', lazy='dynamic', cascade='all, delete-orphan')
    comments = db.relationship('Comment', foreign_keys='Comment.author_id', backref='author', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """设置密码"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def generate_reset_token(self):
        """生成密码重置令牌"""
        self.reset_token = secrets.token_urlsafe(32)
        self.reset_token_expires = datetime.utcnow()
        db.session.commit()
        return self.reset_token
    
    def verify_reset_token(self, token):
        """验证密码重置令牌"""
        if self.reset_token != token:
            return False
        # 令牌有效期为1小时
        from datetime import timedelta
        if datetime.utcnow() - self.reset_token_expires > timedelta(hours=1):
            return False
        return True
    
    def clear_reset_token(self):
        """清除密码重置令牌"""
        self.reset_token = None
        self.reset_token_expires = None
        db.session.commit()
    
    def update_last_login(self):
        """更新最后登录时间"""
        self.last_login = datetime.utcnow()
        db.session.commit()
    
    def to_dict(self, include_private=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'username': self.username,
            'nickname': self.nickname,
            'avatar': self.avatar,
            'bio': self.bio,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
        
        if include_private:
            data.update({
                'email': self.email,
                'phone': self.phone,
                'is_verified': self.is_verified,
                'last_login': self.last_login.isoformat() if self.last_login else None,
            })
        
        return data
    
    def __repr__(self):
        return f'<User {self.username}>'


# 文章标签关联表
article_tags = db.Table('article_tags',
    db.Column('article_id', db.Integer, db.ForeignKey('articles.id'), primary_key=True),
    db.Column('tag_id', db.Integer, db.ForeignKey('tags.id'), primary_key=True)
)


class Category(db.Model):
    """文章分类"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    slug = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联关系
    articles = db.relationship('Article', backref='category', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'description': self.description,
            'article_count': self.articles.count()
        }
    
    def __repr__(self):
        return f'<Category {self.name}>'


class Tag(db.Model):
    """文章标签"""
    __tablename__ = 'tags'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(30), unique=True, nullable=False)
    slug = db.Column(db.String(30), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联关系
    articles = db.relationship('Article', secondary=article_tags, backref=db.backref('tags', lazy='dynamic'))
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'article_count': self.articles.count()
        }
    
    def __repr__(self):
        return f'<Tag {self.name}>'


class Article(db.Model):
    """博客文章"""
    __tablename__ = 'articles'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=True)
    summary = db.Column(db.String(500), nullable=True)
    content = db.Column(db.Text, nullable=False)
    cover_image = db.Column(db.String(255), nullable=True)
    
    # 作者和分类
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    
    # 状态
    status = db.Column(db.String(20), default='published')  # draft, published, archived
    is_top = db.Column(db.Boolean, default=False)  # 是否置顶
    
    # 统计
    view_count = db.Column(db.Integer, default=0)
    like_count = db.Column(db.Integer, default=0)
    comment_count = db.Column(db.Integer, default=0)
    
    # 时间
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at = db.Column(db.DateTime, nullable=True)
    
    # 关联关系
    comments = db.relationship('Comment', backref='article', lazy='dynamic', cascade='all, delete-orphan')
    likes = db.relationship('ArticleLike', backref='article', lazy='dynamic', cascade='all, delete-orphan')
    
    def increment_view(self):
        """增加浏览量"""
        self.view_count += 1
        db.session.commit()
    
    def increment_like(self):
        """增加点赞数"""
        self.like_count += 1
        db.session.commit()
    
    def decrement_like(self):
        """减少点赞数"""
        if self.like_count > 0:
            self.like_count -= 1
            db.session.commit()
    
    def update_comment_count(self):
        """更新评论数"""
        self.comment_count = self.comments.filter_by(is_deleted=False).count()
        db.session.commit()
    
    def to_dict(self, include_content=False, include_author=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'title': self.title,
            'slug': self.slug,
            'summary': self.summary or self.content[:200] + '...' if len(self.content) > 200 else self.content,
            'cover_image': self.cover_image,
            'status': self.status,
            'is_top': self.is_top,
            'view_count': self.view_count,
            'like_count': self.like_count,
            'comment_count': self.comment_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'category': self.category.to_dict() if self.category else None,
            'tags': [tag.to_dict() for tag in self.tags]
        }
        
        if include_content:
            data['content'] = self.content
        
        if include_author and self.author:
            data['author'] = {
                'id': self.author.id,
                'username': self.author.username,
                'nickname': self.author.nickname,
                'avatar': self.author.avatar
            }
        
        return data
    
    def __repr__(self):
        return f'<Article {self.title}>'


class Comment(db.Model):
    """文章评论"""
    __tablename__ = 'comments'
    
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    
    # 作者和文章
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    article_id = db.Column(db.Integer, db.ForeignKey('articles.id'), nullable=False)
    
    # 回复功能
    parent_id = db.Column(db.Integer, db.ForeignKey('comments.id'), nullable=True)
    reply_to_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # 状态
    is_deleted = db.Column(db.Boolean, default=False)
    
    # 时间
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    replies = db.relationship('Comment', backref=db.backref('parent', remote_side=[id]), lazy='dynamic')
    reply_to_user = db.relationship('User', foreign_keys=[reply_to_user_id])
    
    def to_dict(self, include_replies=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'content': self.content if not self.is_deleted else '该评论已被删除',
            'is_deleted': self.is_deleted,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'author': {
                'id': self.author.id,
                'username': self.author.username,
                'nickname': self.author.nickname,
                'avatar': self.author.avatar
            } if self.author else None
        }
        
        if self.parent_id:
            data['parent_id'] = self.parent_id
        
        if self.reply_to_user:
            data['reply_to'] = {
                'id': self.reply_to_user.id,
                'username': self.reply_to_user.username,
                'nickname': self.reply_to_user.nickname
            }
        
        if include_replies:
            data['replies'] = [reply.to_dict() for reply in self.replies.filter_by(is_deleted=False).order_by(Comment.created_at)]
        
        return data
    
    def __repr__(self):
        return f'<Comment {self.id}>'


class ArticleLike(db.Model):
    """文章点赞记录"""
    __tablename__ = 'article_likes'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    article_id = db.Column(db.Integer, db.ForeignKey('articles.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 唯一约束：每个用户对每篇文章只能点赞一次
    __table_args__ = (db.UniqueConstraint('user_id', 'article_id', name='unique_article_like'),)
    
    def __repr__(self):
        return f'<ArticleLike user={self.user_id} article={self.article_id}>'
