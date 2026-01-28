import os
import uuid
from flask import Blueprint, request, jsonify, current_app, send_from_directory
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from app import db
from app.models import User

user_bp = Blueprint('user', __name__)


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


def process_avatar(file):
    """处理上传的头像图片"""
    # 生成唯一文件名
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"avatar_{uuid.uuid4().hex}.{ext}"
    
    # 保存文件
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    return filename


@user_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """获取用户资料"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    return jsonify({
        'success': True,
        'data': {'user': user.to_dict(include_private=True)}
    }), 200


@user_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """更新用户资料"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'message': '请求数据不能为空'}), 400
    
    # 可更新的字段
    allowed_fields = ['nickname', 'phone', 'bio']
    
    try:
        for field in allowed_fields:
            if field in data:
                value = data[field]
                if value is not None:
                    value = str(value).strip()
                    if field == 'phone' and value:
                        # 简单的手机号验证
                        if not value.replace('-', '').replace(' ', '').isdigit():
                            return jsonify({'success': False, 'message': '电话号码格式不正确'}), 400
                setattr(user, field, value if value else None)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '资料更新成功',
            'data': {'user': user.to_dict(include_private=True)}
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'更新失败: {str(e)}'}), 500


@user_bp.route('/email', methods=['PUT'])
@jwt_required()
def update_email():
    """更新邮箱"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'message': '请求数据不能为空'}), 400
    
    new_email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    if not new_email or not password:
        return jsonify({'success': False, 'message': '邮箱和密码不能为空'}), 400
    
    # 验证密码
    if not user.check_password(password):
        return jsonify({'success': False, 'message': '密码错误'}), 401
    
    # 检查邮箱格式
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, new_email):
        return jsonify({'success': False, 'message': '邮箱格式不正确'}), 400
    
    # 检查邮箱是否已被使用
    if new_email != user.email and User.query.filter_by(email=new_email).first():
        return jsonify({'success': False, 'message': '该邮箱已被使用'}), 409
    
    try:
        user.email = new_email
        user.is_verified = False  # 更改邮箱后需要重新验证
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '邮箱更新成功',
            'data': {'user': user.to_dict(include_private=True)}
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'更新失败: {str(e)}'}), 500


@user_bp.route('/password', methods=['PUT'])
@jwt_required()
def change_password():
    """修改密码"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'message': '请求数据不能为空'}), 400
    
    current_password = data.get('current_password', '')
    new_password = data.get('new_password', '')
    
    if not current_password or not new_password:
        return jsonify({'success': False, 'message': '当前密码和新密码不能为空'}), 400
    
    # 验证当前密码
    if not user.check_password(current_password):
        return jsonify({'success': False, 'message': '当前密码错误'}), 401
    
    # 验证新密码强度
    if len(new_password) < 6:
        return jsonify({'success': False, 'message': '新密码长度至少6位'}), 400
    
    try:
        user.set_password(new_password)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '密码修改成功'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'修改失败: {str(e)}'}), 500


@user_bp.route('/avatar', methods=['POST'])
@jwt_required()
def upload_avatar():
    """上传头像"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    # 检查是否有文件
    if 'avatar' not in request.files:
        return jsonify({'success': False, 'message': '请选择要上传的图片'}), 400
    
    file = request.files['avatar']
    
    if file.filename == '':
        return jsonify({'success': False, 'message': '请选择要上传的图片'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({
            'success': False, 
            'message': '不支持的文件格式，请上传 PNG、JPG 或 GIF 格式的图片'
        }), 400
    
    try:
        # 处理并保存头像
        filename = process_avatar(file)
        
        # 删除旧头像
        if user.avatar:
            old_avatar_path = os.path.join(current_app.config['UPLOAD_FOLDER'], user.avatar)
            if os.path.exists(old_avatar_path):
                os.remove(old_avatar_path)
        
        # 更新用户头像
        user.avatar = filename
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '头像上传成功',
            'data': {
                'avatar': filename,
                'avatar_url': f'/api/user/avatar/{filename}'
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'上传失败: {str(e)}'}), 500


@user_bp.route('/avatar/<filename>', methods=['GET'])
def get_avatar(filename):
    """获取头像图片"""
    import os
    upload_folder = os.path.abspath(current_app.config['UPLOAD_FOLDER'])
    file_path = os.path.join(upload_folder, filename)
    
    # 安全检查：确保文件在 uploads 目录内
    if not os.path.abspath(file_path).startswith(upload_folder):
        return jsonify({'success': False, 'message': '无效的文件名'}), 400
    
    if not os.path.exists(file_path):
        return jsonify({'success': False, 'message': '头像不存在'}), 404
    
    try:
        return send_from_directory(upload_folder, filename)
    except Exception as e:
        return jsonify({'success': False, 'message': '头像不存在'}), 404


@user_bp.route('/avatar', methods=['DELETE'])
@jwt_required()
def delete_avatar():
    """删除头像"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    if not user.avatar:
        return jsonify({'success': False, 'message': '您还没有上传头像'}), 400
    
    try:
        # 删除头像文件
        avatar_path = os.path.join(current_app.config['UPLOAD_FOLDER'], user.avatar)
        if os.path.exists(avatar_path):
            os.remove(avatar_path)
        
        # 清空用户头像字段
        user.avatar = None
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '头像已删除'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500


@user_bp.route('/public/<username>', methods=['GET'])
def get_public_profile(username):
    """获取用户公开资料"""
    user = User.query.filter_by(username=username).first()
    
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    return jsonify({
        'success': True,
        'data': {'user': user.to_dict(include_private=False)}
    }), 200
