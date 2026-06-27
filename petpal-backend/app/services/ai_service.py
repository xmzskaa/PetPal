"""
PetPal 宠伴 - AI 鉴定服务

支持多种 AI 方案，只需配置一个即可使用。
推荐路线：百度AI（品种识别）+ 通义千问（综合分析）
"""

import os
import json
import base64
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# ─── 方案 A：百度 AI 宠物识别 ─────────────────────
def baidu_access_token():
    """获取百度AI接口 access_token"""
    import requests
    api_key = os.getenv('BAIDU_API_KEY', '')
    secret_key = os.getenv('BAIDU_SECRET_KEY', '')
    if not api_key or not secret_key:
        return None
    url = 'https://aip.baidubce.com/oauth/2.0/token'
    params = {'grant_type': 'client_credentials', 'client_id': api_key, 'client_secret': secret_key}
    resp = requests.post(url, params=params, timeout=5)
    if resp.status_code == 200:
        return resp.json().get('access_token')
    return None

def baidu_pet_recognize(image_data):
    """
    调用百度AI宠物识别 API
    返回: { 'breed': '英短蓝猫', 'confidence': 0.85, 'species': 'cat' }
    """
    import requests
    token = baidu_access_token()
    if not token:
        return None
    url = f'https://aip.baidubce.com/rest/2.0/image-classify/v1/pet?access_token={token}'
    # image_data 是 base64 编码的图片
    if not image_data.startswith('data:'):
        image_b64 = base64.b64encode(image_data).decode('utf-8')
    else:
        image_b64 = image_data.split(',')[1]
    resp = requests.post(url, data={'image': image_b64}, timeout=10)
    if resp.status_code != 200:
        return None
    result = resp.json()
    if 'result' in result and result['result']:
        top = result['result'][0]
        return {
            'breed': top.get('name', '未知品种'),
            'confidence': top.get('score', 0),
            'species': 'cat' if '猫' in top.get('name', '') else 'dog',
            'source': 'baidu'
        }
    return None


# ─── 方案 B：LLM 综合分析（通义千问 / GPT-4o / 文心一言） ─────
def llm_analyze_pet(image_data, image_format='png'):
    """
    调用 LLM 分析宠物照片，返回完整的鉴定报告 JSON。
    支持：GPT-4o / 通义千问VL / 文心一言
    """
    import requests

    api_key = os.getenv('LLM_API_KEY', '')
    api_url = os.getenv('LLM_API_URL', '')
    model = os.getenv('LLM_MODEL', 'gpt-4o')

    if not api_key:
        logger.warning('未配置 LLM_API_KEY，返回模拟数据')
        return _mock_analysis()

    # 构造 base64 image
    if isinstance(image_data, bytes):
        image_b64 = base64.b64encode(image_data).decode('utf-8')
    else:
        image_b64 = image_data

    # ── 提示词 ──
    system_prompt = """你是一位专业的宠物鉴定专家。请根据用户上传的宠物照片，输出一份完整的鉴定报告。
请严格按照以下 JSON 格式返回，不要包含其他内容：

{
  "breed": {"name": "品种名称", "confidence": "纯度百分比(如85%)", "description": "品种特征描述"},
  "age": {"estimate": "年龄区间(如2-3岁)", "basis": "判断依据"},
  "emotion": {"state": "当前情绪", "detail": "从面部/姿态观察到的表现"},
  "health": {"coat": "毛发状态描述", "eyes": "眼睛状态描述", "posture": "体态描述", "warning": "健康提醒(无异常则写'暂无异常')", "disclaimer": "本报告仅供参考，不替代专业兽医诊断"},
  "behavior": {"analysis": "行为解读", "fun_fact": "一个关于该品种的趣味冷知识"}
}"""

    # 构造请求
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }

    payload = {
        'model': model,
        'messages': [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': [
                {'type': 'text', 'text': '请分析这张宠物照片：'},
                {'type': 'image_url', 'image_url': {'url': f'data:image/{image_format};base64,{image_b64}'}}
            ]}
        ],
        'temperature': 0.3,
        'max_tokens': 2000
    }

    try:
        resp = requests.post(api_url, headers=headers, json=payload, timeout=30)
        if resp.status_code != 200:
            logger.error(f'LLM API error: {resp.status_code} {resp.text[:200]}')
            return _mock_analysis()

        content = resp.json()['choices'][0]['message']['content']
        # 提取 JSON
        import re
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        return _mock_analysis()

    except Exception as e:
        logger.error(f'LLM API call failed: {e}')
        return _mock_analysis()


# ─── 方案 C：模拟数据（开发测试用，不依赖任何 API） ─────
def _mock_analysis():
    """返回模拟的鉴定结果，供开发测试使用"""
    import random
    breeds_cat = ['英短蓝猫', '美短虎斑', '布偶猫', '橘猫', '暹罗猫', '波斯猫', '无毛猫']
    breeds_dog = ['金毛', '哈士奇', '柯基', '泰迪', '柴犬', '萨摩耶', '边牧']
    emotions = ['放松愉悦 😊', '好奇探索 🤔', '困倦想睡 😴', '紧张警戒 😰', '开心兴奋 🥰']

    species = random.choice(['cat', 'dog'])
    breed_pool = breeds_cat if species == 'cat' else breeds_dog

    return {
        'breed': {
            'name': random.choice(breed_pool),
            'confidence': f'{random.randint(75, 98)}%',
            'description': '该品种性格温顺友好，适合家庭饲养，毛发需要定期打理。'
        },
        'age': {
            'estimate': f'{random.randint(1, 8)}-{random.randint(3, 12)}岁',
            'basis': '根据牙齿磨损程度和体型综合判断'
        },
        'emotion': {
            'state': random.choice(emotions),
            'detail': '耳朵自然放松，眼睛半眯，身体姿态舒展，尾巴自然下垂。'
        },
        'health': {
            'coat': '毛发光泽度良好，无明显脱毛区域',
            'eyes': '眼睛清澈，无异常分泌物',
            'posture': '体态匀称，行动灵活',
            'warning': '暂无异常' if random.random() > 0.3 else '建议关注饮水量和排尿频率',
            'disclaimer': '本报告仅供参考，不替代专业兽医诊断'
        },
        'behavior': {
            'analysis': '它正在用身体蹭你，这是在用气味标记你——你是"它的人"了！',
            'fun_fact': f'{random.choice(breed_pool)}平均每天花{random.choice(["12", "14", "16"])}小时睡觉，是动物界的"睡眠冠军"之一。'
        }
    }


# ─── 对外统一接口 ──────────────────────────────
def analyze_pet_image(image_bytes):
    """
    分析宠物照片，返回完整鉴定报告。
    自动降级：LLM → 百度AI → 模拟数据
    """
    result = llm_analyze_pet(image_bytes)
    if result and result != _mock_analysis():
        return result

    # 尝试百度AI补充品种信息
    breed_info = baidu_pet_recognize(image_bytes)
    if breed_info:
        result['breed'] = {
            'name': breed_info['breed'],
            'confidence': f"{int(breed_info['confidence'] * 100)}%",
            'description': '由百度AI宠物识别接口识别'
        }
        result['breed']['species'] = breed_info['species']

    return result


# ─── 宠物性格标签生成 ──────────────────────────
def generate_personality_tags(analysis_result):
    """根据鉴定结果生成性格标签"""
    breed = analysis_result.get('breed', {}).get('name', '宠物')
    emotion = analysis_result.get('emotion', {}).get('state', '')

    tag_pool = [
        f'标准的{breed}',
        '小吃货 🍽️',
        '起床气十级选手 😤',
        '社恐小公主 👑',
        '社交恐怖分子 🎉',
        '高冷但有亿点点黏人 🥶➡️🥰',
        '拆家专业户 🔨',
        '嘤嘤怪本怪 🥺',
        '跑酷运动员 🏃',
        '职业撒娇选手 💕',
    ]

    import random
    selected = random.sample(tag_pool, 4)
    return selected
