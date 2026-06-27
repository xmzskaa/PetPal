"""
PetPal 宠伴 - 排行榜 API
"""
from datetime import datetime
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import User, Pet

rankings_bp = Blueprint('rankings', __name__)

# 内存排行榜（简化实现，实际可用 Redis）
# 上线后可改用数据库 + 定时任务
_rankings = {
    'cute': {},    # pet_id -> votes
    'funny': {},
    'popular': {},
}
_vote_records = {}  # user_id -> {category -> last_vote_date}


@rankings_bp.route('/list', methods=['GET'])
def get_rankings():
    """获取排行榜"""
    category = request.args.get('category', 'cute')  # cute / funny / popular
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    # 按票数排序
    sorted_pets = sorted(
        _rankings.get(category, {}).items(),
        key=lambda x: x[1],
        reverse=True
    )

    # 分页
    start = (page - 1) * per_page
    end = start + per_page
    page_items = sorted_pets[start:end]

    result = []
    for rank, (pet_id, votes) in enumerate(page_items, start=start + 1):
        pet = Pet.query.get(pet_id)
        if pet:
            result.append({
                'rank': rank,
                'pet': pet.to_dict(),
                'votes': votes
            })

    return jsonify({
        'code': 0,
        'data': {
            'category': category,
            'rankings': result,
            'total': len(sorted_pets),
            'page': page,
            'pages': (len(sorted_pets) + per_page - 1) // per_page
        }
    })


@rankings_bp.route('/vote', methods=['POST'])
def vote():
    """
    为宠物投票
    请求: {"user_id": 1, "pet_id": 1, "category": "cute"}
    """
    data = request.get_json()
    if not data or 'user_id' not in data or 'pet_id' not in data:
        return jsonify({'code': 400, 'msg': '参数不全'}), 400

    user_id = data['user_id']
    pet_id = data['pet_id']
    category = data.get('category', 'cute')

    if category not in _rankings:
        return jsonify({'code': 400, 'msg': '无效的分类'}), 400

    # 检查每日投票限制
    today = datetime.utcnow().strftime('%Y-%m-%d')
    user_key = f'{user_id}_{category}'
    if _vote_records.get(user_key) == today:
        return jsonify({'code': 403, 'msg': '今日已投过票了，明天再来吧'}), 403

    # 检查投票次数（每人每天5票）
    user_total = sum(
        1 for k, v in _vote_records.items()
        if k.startswith(str(user_id)) and v == today
    )
    if user_total >= 5:
        return jsonify({'code': 403, 'msg': '今日投票次数已用完（每日5票）'}), 403

    # 记录投票
    if pet_id not in _rankings[category]:
        _rankings[category][pet_id] = 0
    _rankings[category][pet_id] += 1
    _vote_records[user_key] = today

    return jsonify({
        'code': 0,
        'data': {
            'pet_id': pet_id,
            'category': category,
            'total_votes': _rankings[category][pet_id]
        }
    })
