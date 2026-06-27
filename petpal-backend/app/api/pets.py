"""
PetPal 宠伴 - 宠物档案 API
"""
from datetime import datetime
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import User, Pet, Report

pets_bp = Blueprint('pets', __name__)


@pets_bp.route('/list', methods=['GET'])
def list_pets():
    """获取用户的所有宠物"""
    user_id = request.args.get('user_id', type=int)
    if not user_id:
        return jsonify({'code': 400, 'msg': '缺少用户ID'}), 400

    pets = Pet.query.filter_by(user_id=user_id).order_by(Pet.created_at.desc()).all()
    return jsonify({'code': 0, 'data': [p.to_dict() for p in pets]})


@pets_bp.route('/create', methods=['POST'])
def create_pet():
    """创建宠物档案"""
    data = request.get_json()
    if not data or 'user_id' not in data:
        return jsonify({'code': 400, 'msg': '缺少用户ID'}), 400

    pet = Pet(
        user_id=data['user_id'],
        name=data.get('name', '我的宝贝'),
        species=data.get('species', 'cat'),
        breed=data.get('breed', ''),
        avatar=data.get('avatar', ''),
    )
    db.session.add(pet)
    db.session.commit()

    return jsonify({'code': 0, 'data': pet.to_dict()}), 201


@pets_bp.route('/<int:pet_id>', methods=['GET'])
def get_pet(pet_id):
    """获取单个宠物信息"""
    pet = Pet.query.get(pet_id)
    if not pet:
        return jsonify({'code': 404, 'msg': '宠物不存在'}), 404

    # 获取历史鉴定报告
    reports = Report.query.filter_by(pet_id=pet_id).order_by(
        Report.created_at.desc()).limit(20).all()

    result = pet.to_dict()
    result['reports'] = [r.to_dict() for r in reports]
    return jsonify({'code': 0, 'data': result})


@pets_bp.route('/<int:pet_id>/growth', methods=['GET'])
def get_growth(pet_id):
    """获取宠物成长记录（历史报告趋势）"""
    pet = Pet.query.get(pet_id)
    if not pet:
        return jsonify({'code': 404, 'msg': '宠物不存在'}), 404

    reports = Report.query.filter_by(pet_id=pet_id).order_by(
        Report.created_at.asc()).all()

    growth_data = []
    for r in reports:
        import json
        result = json.loads(r.result_json)
        growth_data.append({
            'date': r.created_at.strftime('%Y-%m-%d'),
            'emotion': result.get('emotion', {}).get('state', ''),
            'health_warning': result.get('health', {}).get('warning', ''),
            'age': result.get('age', {}).get('estimate', ''),
        })

    return jsonify({'code': 0, 'data': {
        'pet': pet.to_dict(),
        'growth': growth_data,
        'total_reports': len(reports)
    }})
