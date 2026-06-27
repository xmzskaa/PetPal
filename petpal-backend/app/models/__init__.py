"""
PetPal 宠伴 - 数据模型
"""
from datetime import datetime
from app.extensions import db


class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    openid = db.Column(db.String(128), unique=True, nullable=False)
    nickname = db.Column(db.String(64), default='宠物主')
    avatar = db.Column(db.String(256), default='')
    level = db.Column(db.String(16), default='free')  # free / monthly / yearly
    expire_at = db.Column(db.DateTime, nullable=True)
    daily_count = db.Column(db.Integer, default=0)      # 今日鉴定次数
    last_visit = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    pets = db.relationship('Pet', backref='owner', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'nickname': self.nickname,
            'avatar': self.avatar,
            'level': self.level,
            'daily_count': self.daily_count,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M'),
        }


class Pet(db.Model):
    """宠物档案模型"""
    __tablename__ = 'pets'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(32), default='我的宝贝')
    species = db.Column(db.String(16), default='cat')    # cat / dog
    breed = db.Column(db.String(64), default='')
    birth_date = db.Column(db.Date, nullable=True)
    avatar = db.Column(db.String(256), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    reports = db.relationship('Report', backref='pet', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'species': self.species,
            'breed': self.breed,
            'birth_date': self.birth_date.strftime('%Y-%m-%d') if self.birth_date else '',
            'avatar': self.avatar,
            'created_at': self.created_at.strftime('%Y-%m-%d'),
        }


class Report(db.Model):
    """鉴定报告模型"""
    __tablename__ = 'reports'

    id = db.Column(db.Integer, primary_key=True)
    pet_id = db.Column(db.Integer, db.ForeignKey('pets.id'), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    image_path = db.Column(db.String(256), nullable=False)

    # 鉴定结果（JSON 字符串）
    result_json = db.Column(db.Text, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        import json
        return {
            'id': self.id,
            'pet_id': self.pet_id,
            'image_path': self.image_path,
            'result': json.loads(self.result_json),
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M'),
        }


class Order(db.Model):
    """订单模型"""
    __tablename__ = 'orders'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    order_type = db.Column(db.String(16), nullable=False)  # single / monthly / yearly
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(16), default='pending')   # pending / paid / expired
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'order_type': self.order_type,
            'amount': self.amount,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M'),
        }
