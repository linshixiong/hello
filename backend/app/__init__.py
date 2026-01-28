from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_mail import Mail
from flask_cors import CORS
from config import Config

db = SQLAlchemy()
jwt = JWTManager()
mail = Mail()


@jwt.unauthorized_loader
def unauthorized_callback(callback):
    return jsonify({
        'success': False,
        'message': '请先登录'
    }), 401


@jwt.invalid_token_loader
def invalid_token_callback(callback):
    return jsonify({
        'success': False,
        'message': '登录已过期，请重新登录'
    }), 401


@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({
        'success': False,
        'message': '登录已过期，请重新登录'
    }), 401


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # 初始化扩展
    db.init_app(app)
    jwt.init_app(app)
    mail.init_app(app)
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:5173", "http://127.0.0.1:5173", "http://10.15.11.157:5173"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Authorization", "Content-Type"],
            "supports_credentials": True
        }
    })
    
    # 注册蓝图
    from app.routes.auth import auth_bp
    from app.routes.user import user_bp
    from app.routes.blog import blog_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(user_bp, url_prefix='/api/user')
    app.register_blueprint(blog_bp, url_prefix='/api/blog')
    
    # 创建上传目录
    import os
    upload_folder = app.config['UPLOAD_FOLDER']
    if not os.path.exists(upload_folder):
        os.makedirs(upload_folder)
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
    
    return app
