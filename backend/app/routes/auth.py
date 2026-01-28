from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from app import db, mail
from app.models import User
from flask_mail import Message
import re

auth_bp = Blueprint('auth', __name__)


def validate_email(email):
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_password(password):
    """验证密码强度"""
    if len(password) < 6:
        return False, "密码长度至少6位"
    return True, ""


def send_reset_email(user, token):
    """发送密码重置邮件"""
    reset_url = f"{current_app.config['FRONTEND_URL']}/reset-password?token={token}"
    
    msg = Message(
        subject='密码重置请求',
        recipients=[user.email],
        body=f'''
您好 {user.username}，

您请求重置密码。请点击以下链接重置您的密码：

{reset_url}

此链接将在1小时后失效。

如果您没有请求重置密码，请忽略此邮件。

谢谢！
        ''',
        html=f'''
<p>您好 <strong>{user.username}</strong>，</p>
<p>您请求重置密码。请点击以下链接重置您的密码：</p>
<p><a href="{reset_url}">{reset_url}</a></p>
<p>此链接将在1小时后失效。</p>
<p>如果您没有请求重置密码，请忽略此邮件。</p>
<p>谢谢！</p>
        '''
    )
    mail.send(msg)


@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()
    
    # 验证必填字段
    if not data:
        return jsonify({'success': False, 'message': '请求数据不能为空'}), 400
    
    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    # 验证输入
    if not username or not email or not password:
        return jsonify({'success': False, 'message': '用户名、邮箱和密码不能为空'}), 400
    
    if len(username) < 3 or len(username) > 20:
        return jsonify({'success': False, 'message': '用户名长度必须在3-20个字符之间'}), 400
    
    if not validate_email(email):
        return jsonify({'success': False, 'message': '邮箱格式不正确'}), 400
    
    is_valid, msg = validate_password(password)
    if not is_valid:
        return jsonify({'success': False, 'message': msg}), 400
    
    # 检查用户名和邮箱是否已存在
    if User.query.filter_by(username=username).first():
        return jsonify({'success': False, 'message': '用户名已被使用'}), 409
    
    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': '邮箱已被注册'}), 409
    
    # 创建新用户
    try:
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        # 生成令牌
        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        
        return jsonify({
            'success': True,
            'message': '注册成功',
            'data': {
                'user': user.to_dict(include_private=True),
                'access_token': access_token,
                'refresh_token': refresh_token
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'注册失败: {str(e)}'}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'message': '请求数据不能为空'}), 400
    
    # 支持用户名或邮箱登录
    login_id = data.get('username', '').strip() or data.get('email', '').strip()
    password = data.get('password', '')
    remember = data.get('remember', False)
    
    if not login_id or not password:
        return jsonify({'success': False, 'message': '用户名/邮箱和密码不能为空'}), 400
    
    # 查找用户
    user = User.query.filter(
        db.or_(User.username == login_id, User.email == login_id.lower())
    ).first()
    
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    if not user.is_active:
        return jsonify({'success': False, 'message': '账户已被禁用'}), 403
    
    if not user.check_password(password):
        return jsonify({'success': False, 'message': '密码错误'}), 401
    
    # 更新最后登录时间
    user.update_last_login()
    
    # 生成令牌
    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id), expires_delta=False if not remember else None)
    
    return jsonify({
        'success': True,
        'message': '登录成功',
        'data': {
            'user': user.to_dict(include_private=True),
            'access_token': access_token,
            'refresh_token': refresh_token
        }
    }), 200


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """刷新访问令牌"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user or not user.is_active:
        return jsonify({'success': False, 'message': '用户不存在或已被禁用'}), 401
    
    access_token = create_access_token(identity=str(user_id))
    
    return jsonify({
        'success': True,
        'data': {'access_token': access_token}
    }), 200


@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """请求密码重置"""
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'message': '请求数据不能为空'}), 400
    
    email = data.get('email', '').strip().lower()
    
    if not email:
        return jsonify({'success': False, 'message': '邮箱不能为空'}), 400
    
    if not validate_email(email):
        return jsonify({'success': False, 'message': '邮箱格式不正确'}), 400
    
    user = User.query.filter_by(email=email).first()
    
    # 即使用户不存在也返回成功，防止邮箱枚举攻击
    if not user:
        return jsonify({
            'success': True,
            'message': '如果该邮箱已注册，我们将发送密码重置链接'
        }), 200
    
    try:
        # 生成重置令牌
        token = user.generate_reset_token()
        
        # 发送邮件
        send_reset_email(user, token)
        
        return jsonify({
            'success': True,
            'message': '密码重置链接已发送到您的邮箱'
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'发送邮件失败: {str(e)}'}), 500


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """重置密码"""
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'message': '请求数据不能为空'}), 400
    
    token = data.get('token', '')
    new_password = data.get('new_password', '')
    
    if not token or not new_password:
        return jsonify({'success': False, 'message': '令牌和新密码不能为空'}), 400
    
    is_valid, msg = validate_password(new_password)
    if not is_valid:
        return jsonify({'success': False, 'message': msg}), 400
    
    # 查找用户
    user = User.query.filter_by(reset_token=token).first()
    
    if not user or not user.verify_reset_token(token):
        return jsonify({'success': False, 'message': '重置链接无效或已过期'}), 400
    
    try:
        # 更新密码
        user.set_password(new_password)
        user.clear_reset_token()
        
        return jsonify({
            'success': True,
            'message': '密码重置成功，请使用新密码登录'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'密码重置失败: {str(e)}'}), 500


@auth_bp.route('/verify-reset-token', methods=['GET'])
def verify_reset_token():
    """验证重置令牌是否有效"""
    token = request.args.get('token', '')
    
    if not token:
        return jsonify({'success': False, 'message': '令牌不能为空'}), 400
    
    user = User.query.filter_by(reset_token=token).first()
    
    if not user or not user.verify_reset_token(token):
        return jsonify({'success': False, 'message': '重置链接无效或已过期'}), 400
    
    return jsonify({
        'success': True,
        'message': '令牌有效',
        'data': {'email': user.email}
    }), 200
