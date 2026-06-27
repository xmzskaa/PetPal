"""
PetPal 宠伴 - 用户认证 API
"""
import hashlib
from datetime import datetime
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    用户登录（简化版：用设备ID代替微信登录）
    请求: {"device_id": "xxx", "nickname": "xxx", "avatar": "xxx"}
    """
    data = request.get_json()
    if not data or 'device_id' not in data:
        return jsonify({'code': 400, 'msg': '缺少设备ID'}), 400

    device_id = data['device_id']
    # 用 device_id 的 hash 模拟 openid
    openid = hashlib.md5(device_id.encode()).hexdigest()

    user = User.query.filter_by(openid=openid).first()
    if not user:
        # 新用户注册
        user = User(
            openid=openid,
            nickname=data.get('nickname', '宠物主'),
            avatar=data.get('avatar', ''),
            level='free',
            daily_count=0,
            last_visit=datetime.utcnow()
        )
        db.session.add(user)
        db.session.commit()

    # 检查每日次数是否需要重置（不同日期则重置）
    if user.last_visit.date() != datetime.utcnow().date():
        user.daily_count = 0
    user.last_visit = datetime.utcnow()
    db.session.commit()

    return jsonify({'code': 0, 'data': user.to_dict()})


@auth_bp.route('/info', methods=['GET'])
def get_user_info():
    """获取用户信息"""
    user_id = request.args.get('user_id', type=int)
    if not user_id:
        return jsonify({'code': 400, 'msg': '缺少用户ID'}), 400

    user = User.query.get(user_id)
    if not user:
        return jsonify({'code': 404, 'msg': '用户不存在'}), 404

    return jsonify({'code': 0, 'data': user.to_dict()})
