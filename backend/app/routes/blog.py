import os
import uuid
import re
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from sqlalchemy import desc, or_
from app import db
from app.models import Article, Category, Tag, Comment, ArticleLike, User

blog_bp = Blueprint('blog', __name__)


def generate_slug(text, model=None, exclude_id=None):
    """生成 URL 友好的 slug"""
    # 转换为小写，替换空格为连字符
    slug = re.sub(r'[^\w\s-]', '', text.lower())
    slug = re.sub(r'[-\s]+', '-', slug)
    slug = slug[:200]  # 限制长度
    
    # 检查是否已存在
    if model:
        original_slug = slug
        counter = 1
        while True:
            query = model.query.filter_by(slug=slug)
            if exclude_id:
                query = query.filter(model.id != exclude_id)
            if not query.first():
                break
            slug = f"{original_slug}-{counter}"
            counter += 1
    
    return slug


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


# ==================== 分类管理 ====================

@blog_bp.route('/categories', methods=['GET'])
def get_categories():
    """获取所有分类"""
    categories = Category.query.all()
    return jsonify({
        'success': True,
        'data': {'categories': [cat.to_dict() for cat in categories]}
    }), 200


@blog_bp.route('/categories', methods=['POST'])
@jwt_required()
def create_category():
    """创建分类（管理员功能，暂开放给所有登录用户）"""
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'success': False, 'message': '分类名称不能为空'}), 400
    
    name = data['name'].strip()
    slug = data.get('slug', '').strip() or generate_slug(name)
    description = data.get('description', '').strip()
    
    # 检查分类名是否已存在
    if Category.query.filter_by(name=name).first():
        return jsonify({'success': False, 'message': '分类名称已存在'}), 409
    
    if Category.query.filter_by(slug=slug).first():
        return jsonify({'success': False, 'message': '分类标识已存在'}), 409
    
    try:
        category = Category(name=name, slug=slug, description=description)
        db.session.add(category)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '分类创建成功',
            'data': {'category': category.to_dict()}
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'创建失败: {str(e)}'}), 500


# ==================== 标签管理 ====================

@blog_bp.route('/tags', methods=['GET'])
def get_tags():
    """获取所有标签"""
    tags = Tag.query.all()
    return jsonify({
        'success': True,
        'data': {'tags': [tag.to_dict() for tag in tags]}
    }), 200


@blog_bp.route('/tags', methods=['POST'])
@jwt_required()
def create_tag():
    """创建标签"""
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'success': False, 'message': '标签名称不能为空'}), 400
    
    name = data['name'].strip()
    slug = data.get('slug', '').strip() or generate_slug(name)
    
    # 检查标签名是否已存在
    if Tag.query.filter_by(name=name).first():
        return jsonify({'success': False, 'message': '标签名称已存在'}), 409
    
    if Tag.query.filter_by(slug=slug).first():
        return jsonify({'success': False, 'message': '标签标识已存在'}), 409
    
    try:
        tag = Tag(name=name, slug=slug)
        db.session.add(tag)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '标签创建成功',
            'data': {'tag': tag.to_dict()}
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'创建失败: {str(e)}'}), 500


# ==================== 文章管理 ====================

@blog_bp.route('/articles', methods=['GET'])
def get_articles():
    """获取文章列表"""
    # 查询参数
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    category_id = request.args.get('category_id', type=int)
    tag_id = request.args.get('tag_id', type=int)
    author_id = request.args.get('author_id', type=int)
    keyword = request.args.get('keyword', '').strip()
    status = request.args.get('status', 'published')  # 默认只显示已发布
    
    # 构建查询
    query = Article.query
    
    # 筛选条件
    if status:
        query = query.filter_by(status=status)
    if category_id:
        query = query.filter_by(category_id=category_id)
    if tag_id:
        query = query.join(Article.tags).filter(Tag.id == tag_id)
    if author_id:
        query = query.filter_by(author_id=author_id)
    if keyword:
        query = query.filter(or_(
            Article.title.contains(keyword),
            Article.summary.contains(keyword),
            Article.content.contains(keyword)
        ))
    
    # 排序：置顶优先，然后按发布时间倒序
    query = query.order_by(desc(Article.is_top), desc(Article.published_at), desc(Article.created_at))
    
    # 分页
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    articles = pagination.items
    
    return jsonify({
        'success': True,
        'data': {
            'articles': [article.to_dict(include_author=True) for article in articles],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages,
                'has_next': pagination.has_next,
                'has_prev': pagination.has_prev
            }
        }
    }), 200


@blog_bp.route('/articles/<int:article_id>', methods=['GET'])
def get_article(article_id):
    """获取文章详情"""
    article = Article.query.get(article_id)
    
    if not article:
        return jsonify({'success': False, 'message': '文章不存在'}), 404
    
    # 增加浏览量
    article.increment_view()
    
    # 检查当前用户是否点赞
    current_user_id = None
    try:
        from flask_jwt_extended import verify_jwt_in_request
        verify_jwt_in_request(optional=True)
        current_user_id = int(get_jwt_identity())
    except:
        pass
    
    is_liked = False
    if current_user_id:
        is_liked = ArticleLike.query.filter_by(
            user_id=current_user_id,
            article_id=article_id
        ).first() is not None
    
    data = article.to_dict(include_content=True, include_author=True)
    data['is_liked'] = is_liked
    
    return jsonify({
        'success': True,
        'data': {'article': data}
    }), 200


@blog_bp.route('/articles', methods=['POST'])
@jwt_required()
def create_article():
    """创建文章"""
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'message': '请求数据不能为空'}), 400
    
    title = data.get('title', '').strip()
    content = data.get('content', '').strip()
    
    if not title:
        return jsonify({'success': False, 'message': '文章标题不能为空'}), 400
    if not content:
        return jsonify({'success': False, 'message': '文章内容不能为空'}), 400
    
    # 生成 slug
    slug = data.get('slug', '').strip() or generate_slug(title, Article)
    
    # 检查 slug 是否已存在
    if Article.query.filter_by(slug=slug).first():
        return jsonify({'success': False, 'message': '文章标识已存在'}), 409
    
    try:
        article = Article(
            title=title,
            slug=slug,
            summary=data.get('summary', '').strip(),
            content=content,
            cover_image=data.get('cover_image'),
            author_id=user_id,
            category_id=data.get('category_id'),
            status=data.get('status', 'published'),
            is_top=data.get('is_top', False)
        )
        
        # 处理标签
        tag_ids = data.get('tag_ids', [])
        if tag_ids:
            tags = Tag.query.filter(Tag.id.in_(tag_ids)).all()
            article.tags.extend(tags)
        
        # 设置发布时间
        if article.status == 'published':
            article.published_at = datetime.utcnow()
        
        db.session.add(article)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '文章创建成功',
            'data': {'article': article.to_dict(include_content=True, include_author=True)}
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'创建失败: {str(e)}'}), 500


@blog_bp.route('/articles/<int:article_id>', methods=['PUT'])
@jwt_required()
def update_article(article_id):
    """更新文章"""
    user_id = int(get_jwt_identity())
    article = Article.query.get(article_id)
    
    if not article:
        return jsonify({'success': False, 'message': '文章不存在'}), 404
    
    # 检查权限（只有作者可以修改）
    if article.author_id != user_id:
        return jsonify({'success': False, 'message': '没有权限修改此文章'}), 403
    
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': '请求数据不能为空'}), 400
    
    try:
        # 更新字段
        if 'title' in data:
            article.title = data['title'].strip()
        if 'content' in data:
            article.content = data['content'].strip()
        if 'summary' in data:
            article.summary = data['summary'].strip()
        if 'cover_image' in data:
            article.cover_image = data['cover_image']
        if 'category_id' in data:
            article.category_id = data['category_id']
        if 'status' in data:
            article.status = data['status']
            # 如果是发布状态且之前未发布，设置发布时间
            if article.status == 'published' and not article.published_at:
                article.published_at = datetime.utcnow()
        if 'is_top' in data:
            article.is_top = data['is_top']
        
        # 更新标签
        if 'tag_ids' in data:
            article.tags = []
            if data['tag_ids']:
                tags = Tag.query.filter(Tag.id.in_(data['tag_ids'])).all()
                article.tags.extend(tags)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '文章更新成功',
            'data': {'article': article.to_dict(include_content=True, include_author=True)}
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'更新失败: {str(e)}'}), 500


@blog_bp.route('/articles/<int:article_id>', methods=['DELETE'])
@jwt_required()
def delete_article(article_id):
    """删除文章"""
    user_id = int(get_jwt_identity())
    article = Article.query.get(article_id)
    
    if not article:
        return jsonify({'success': False, 'message': '文章不存在'}), 404
    
    # 检查权限
    if article.author_id != user_id:
        return jsonify({'success': False, 'message': '没有权限删除此文章'}), 403
    
    try:
        db.session.delete(article)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '文章删除成功'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500


# ==================== 文章点赞 ====================

@blog_bp.route('/articles/<int:article_id>/like', methods=['POST'])
@jwt_required()
def like_article(article_id):
    """点赞/取消点赞文章"""
    user_id = int(get_jwt_identity())
    article = Article.query.get(article_id)
    
    if not article:
        return jsonify({'success': False, 'message': '文章不存在'}), 404
    
    # 检查是否已点赞
    existing_like = ArticleLike.query.filter_by(
        user_id=user_id,
        article_id=article_id
    ).first()
    
    try:
        if existing_like:
            # 取消点赞
            db.session.delete(existing_like)
            article.decrement_like()
            is_liked = False
            message = '已取消点赞'
        else:
            # 添加点赞
            like = ArticleLike(user_id=user_id, article_id=article_id)
            db.session.add(like)
            article.increment_like()
            is_liked = True
            message = '点赞成功'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': message,
            'data': {
                'is_liked': is_liked,
                'like_count': article.like_count
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'操作失败: {str(e)}'}), 500


# ==================== 评论管理 ====================

@blog_bp.route('/articles/<int:article_id>/comments', methods=['GET'])
def get_comments(article_id):
    """获取文章评论列表"""
    article = Article.query.get(article_id)
    if not article:
        return jsonify({'success': False, 'message': '文章不存在'}), 404
    
    # 只获取一级评论（不包含回复）
    comments = Comment.query.filter_by(
        article_id=article_id,
        parent_id=None,
        is_deleted=False
    ).order_by(desc(Comment.created_at)).all()
    
    return jsonify({
        'success': True,
        'data': {
            'comments': [comment.to_dict(include_replies=True) for comment in comments]
        }
    }), 200


@blog_bp.route('/articles/<int:article_id>/comments', methods=['POST'])
@jwt_required()
def create_comment(article_id):
    """创建评论"""
    user_id = int(get_jwt_identity())
    article = Article.query.get(article_id)
    
    if not article:
        return jsonify({'success': False, 'message': '文章不存在'}), 404
    
    data = request.get_json()
    if not data or not data.get('content', '').strip():
        return jsonify({'success': False, 'message': '评论内容不能为空'}), 400
    
    content = data['content'].strip()
    parent_id = data.get('parent_id')
    reply_to_user_id = data.get('reply_to_user_id')
    
    # 检查父评论是否存在
    if parent_id:
        parent_comment = Comment.query.get(parent_id)
        if not parent_comment or parent_comment.article_id != article_id:
            return jsonify({'success': False, 'message': '回复的评论不存在'}), 404
    
    try:
        comment = Comment(
            content=content,
            author_id=user_id,
            article_id=article_id,
            parent_id=parent_id,
            reply_to_user_id=reply_to_user_id
        )
        db.session.add(comment)
        db.session.commit()
        
        # 更新文章评论数
        article.update_comment_count()
        
        return jsonify({
            'success': True,
            'message': '评论成功',
            'data': {'comment': comment.to_dict(include_replies=False)}
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'评论失败: {str(e)}'}), 500


@blog_bp.route('/comments/<int:comment_id>', methods=['DELETE'])
@jwt_required()
def delete_comment(comment_id):
    """删除评论（软删除）"""
    user_id = int(get_jwt_identity())
    comment = Comment.query.get(comment_id)
    
    if not comment:
        return jsonify({'success': False, 'message': '评论不存在'}), 404
    
    # 检查权限（只有评论作者可以删除）
    if comment.author_id != user_id:
        return jsonify({'success': False, 'message': '没有权限删除此评论'}), 403
    
    try:
        comment.is_deleted = True
        db.session.commit()
        
        # 更新文章评论数
        comment.article.update_comment_count()
        
        return jsonify({
            'success': True,
            'message': '评论删除成功'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500


# ==================== 统计信息 ====================

@blog_bp.route('/stats', methods=['GET'])
def get_stats():
    """获取博客统计信息"""
    stats = {
        'article_count': Article.query.filter_by(status='published').count(),
        'category_count': Category.query.count(),
        'tag_count': Tag.query.count(),
        'comment_count': Comment.query.filter_by(is_deleted=False).count()
    }
    
    # 热门文章（按浏览量）
    hot_articles = Article.query.filter_by(status='published').order_by(
        desc(Article.view_count)
    ).limit(5).all()
    
    stats['hot_articles'] = [article.to_dict(include_author=True) for article in hot_articles]
    
    # 最新文章
    latest_articles = Article.query.filter_by(status='published').order_by(
        desc(Article.published_at)
    ).limit(5).all()
    
    stats['latest_articles'] = [article.to_dict(include_author=True) for article in latest_articles]
    
    return jsonify({
        'success': True,
        'data': {'stats': stats}
    }), 200
