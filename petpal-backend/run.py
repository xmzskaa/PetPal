"""
PetPal 宠伴 - Flask 应用入口
"""
import os
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

from app.extensions import db, migrate

load_dotenv()

def create_app():
    app = Flask(__name__)

    # 配置
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'petpal-dev-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///petpal.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', './uploads')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

    # 确保上传目录存在
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # 初始化扩展
    CORS(app)
    db.init_app(app)
    migrate.init_app(app, db)

    # 注册蓝图
    from app.api.auth import auth_bp
    from app.api.pets import pets_bp
    from app.api.analysis import analysis_bp
    from app.api.rankings import rankings_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(pets_bp, url_prefix='/api/pets')
    app.register_blueprint(analysis_bp, url_prefix='/api/analysis')
    app.register_blueprint(rankings_bp, url_prefix='/api/rankings')

    # 创建数据库表
    with app.app_context():
        from app.models import User, Pet, Report, Order  # noqa
        db.create_all()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=False, host='0.0.0.0', port=5000)
