"""
PetPal 宠伴 - 鉴定分析 API
"""
import os
import json
import uuid
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from app.extensions import db
from app.models import User, Pet, Report
from app.services.ai_service import analyze_pet_image, generate_personality_tags

analysis_bp = Blueprint('analysis', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@analysis_bp.route('/upload', methods=['POST'])
def upload_and_analyze():
    """
    上传宠物照片并分析
    请求: multipart/form-data
      - image: 图片文件
      - user_id: 用户ID
      - pet_id: 宠物ID（可选）
    返回: 鉴定报告
    """
    # 校验参数
    if 'image' not in request.files:
        return jsonify({'code': 400, 'msg': '请上传图片'}), 400
    if 'user_id' not in request.form:
        return jsonify({'code': 400, 'msg': '缺少用户ID'}), 400

    file = request.files['image']
    user_id = int(request.form['user_id'])
    pet_id = request.form.get('pet_id', type=int)

    if not file or not allowed_file(file.filename):
        return jsonify({'code': 400, 'msg': '不支持的图片格式，请上传 PNG/JPG'}), 400

    # 校验用户
    user = User.query.get(user_id)
    if not user:
        return jsonify({'code': 404, 'msg': '用户不存在'}), 404

    # 检查免费用户每日次数（free 用户每天限 3 次）
    if user.level == 'free' and user.daily_count >= 3:
        return jsonify({
            'code': 403,
            'msg': '今日免费次数已用完，升级会员可无限次使用',
            'need_pay': True
        }), 403

    # 保存图片
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f'{uuid.uuid4().hex}_{int(datetime.utcnow().timestamp())}.{ext}'
    upload_dir = current_app.config['UPLOAD_FOLDER']
    filepath = os.path.join(upload_dir, filename)
    file.save(filepath)

    # AI 分析
    try:
        with open(filepath, 'rb') as f:
            image_bytes = f.read()
        analysis_result = analyze_pet_image(image_bytes)
    except Exception as e:
        current_app.logger.error(f'AI analysis failed: {e}')
        return jsonify({'code': 500, 'msg': '分析出错，请稍后重试'}), 500

    # 生成性格标签
    tags = generate_personality_tags(analysis_result)

    # 组装完整结果
    full_result = {
        'analysis': analysis_result,
        'tags': tags,
        'generated_at': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
    }

    # 保存报告到数据库
    report = Report(
        pet_id=pet_id,
        user_id=user_id,
        image_path=filename,
        result_json=json.dumps(full_result, ensure_ascii=False)
    )
    db.session.add(report)

    # 更新用户每日计数
    user.daily_count = (user.daily_count or 0) + 1
    user.last_visit = datetime.utcnow()

    # 如果用户没有宠物档案，自动创建一个
    if not pet_id:
        species = analysis_result.get('breed', {}).get('species', 'cat')
        breed = analysis_result.get('breed', {}).get('name', '')
        pet = Pet(
            user_id=user_id,
            name='我的宝贝',
            species=species,
            breed=breed,
            avatar=filename
        )
        db.session.add(pet)
        db.session.flush()
        report.pet_id = pet.id

    db.session.commit()

    return jsonify({
        'code': 0,
        'data': {
            'report_id': report.id,
            'pet_id': report.pet_id,
            'image_url': f'/uploads/{filename}',
            'result': full_result,
        }
    })


@analysis_bp.route('/history', methods=['GET'])
def get_history():
    """获取用户的鉴定历史"""
    user_id = request.args.get('user_id', type=int)
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    if not user_id:
        return jsonify({'code': 400, 'msg': '缺少用户ID'}), 400

    pagination = Report.query.filter_by(user_id=user_id).order_by(
        Report.created_at.desc()).paginate(page=page, per_page=per_page)

    return jsonify({
        'code': 0,
        'data': {
            'reports': [r.to_dict() for r in pagination.items],
            'total': pagination.total,
            'page': page,
            'pages': pagination.pages
        }
    })


@analysis_bp.route('/report/<int:report_id>', methods=['GET'])
def get_report(report_id):
    """获取单条鉴定报告详情"""
    report = Report.query.get(report_id)
    if not report:
        return jsonify({'code': 404, 'msg': '报告不存在'}), 404
    return jsonify({'code': 0, 'data': report.to_dict()})


@analysis_bp.route('/poem', methods=['POST'])
def generate_poem():
    """
    AI 宠物情诗生成
    请求: {"pet_name": "喵喵", "breed": "英短", "personality": "高冷"}
    """
    data = request.get_json()
    pet_name = data.get('pet_name', '宝贝')
    breed = data.get('breed', '宠物')
    personality = data.get('personality', '可爱')

    # 模拟生成（实际可以接入LLM）
    poems = [
        f'《午后的{pet_name[:1]}》\n你蜷成一团阳光\n呼噜声丈量着时间\n尾巴尖轻轻抖动\n是在梦里追蝴蝶吗',
        f'《{pet_name}的哲学》\n你总是那么从容\n把一天睡成两半\n一半在梦里\n一半在我的心上',
        f'《{personality}的你》\n全世界都在催我长大\n只有你\n还能让我像孩子一样\n对着空气说话',
    ]
    import random
    return jsonify({
        'code': 0,
        'data': {
            'poem': random.choice(poems),
            'pet_name': pet_name,
        }
    })
