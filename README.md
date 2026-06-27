# PetPal 宠伴 — AI 智能宠物鉴定助手 🐾

> 上传一张照片，AI 帮你看懂你的毛孩子。

## 📱 项目简介

PetPal 是一款基于 AI 图像识别与大语言模型的智能宠物鉴定微信小程序。用户只需拍摄或上传一张宠物照片，AI 即可在数秒内生成一份全方位的综合分析报告，涵盖品种鉴定、年龄预估、情绪解读、健康初筛、行为分析五个维度。

### 附加功能
- 🏷️ **宠物性格标签** — 生成精美性格卡，一键分享
- 📈 **成长记录** — 定期记录宠物变化，可视化成长趋势
- 📖 **宠物百科** — 品种百科 + 饲养指南 + 常见疾病自查
- 🏆 **萌宠排行榜** — 全国宠物打榜，每周更新
- 📝 **AI 宠物情诗** — AI 生成专属小诗

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | 微信小程序（WXML / WXSS / JavaScript） |
| 后端 | Python Flask |
| AI 推理 | 百度AI识别 + 大语言模型（GPT-4o / 通义千问） |
| 数据库 | MySQL + Redis（开发环境使用 SQLite） |
| 部署 | Nginx + Gunicorn |

## 🗂️ 项目结构

```
PetPal/
├── petpal-backend/              # Flask 后端服务
│   ├── run.py                   # 应用入口
│   ├── requirements.txt         # Python 依赖
│   ├── .env                     # 环境配置（API Key 等）
│   └── app/
│       ├── api/                 # API 路由
│       │   ├── auth.py          # 用户认证
│       │   ├── analysis.py      # 鉴定分析（核心）
│       │   ├── pets.py          # 宠物档案
│       │   └── rankings.py      # 排行榜
│       ├── models/              # 数据模型
│       ├── services/
│       │   └── ai_service.py    # AI 鉴定服务
│       └── extensions.py        # Flask 扩展
│
├── petpal-miniprogram/          # 微信小程序前端
│   ├── app.js / app.json / app.wxss
│   ├── pages/
│   │   ├── index/               # 首页（拍照鉴定）
│   │   ├── report/              # 鉴定报告
│   │   ├── pet/                 # 宠物档案
│   │   │   └── growth/          # 成长记录
│   │   ├── ranking/             # 排行榜
│   │   └── mine/                # 个人中心
│   └── assets/                  # 静态资源
│
└── docs/                        # 项目文档
```

## ⚡ 快速开始

### 后端

```bash
cd petpal-backend
pip install -r requirements.txt
python run.py
```

后端运行在 `http://127.0.0.1:5000`

### 前端

1. 下载 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)
2. 导入 `petpal-miniprogram` 文件夹
3. 修改 `app.js` 中的 `baseUrl` 为后端地址
4. 点击编译

### AI 配置（可选）

在 `.env` 中配置 API Key：

| 变量 | 说明 | 获取方式 |
|------|------|---------|
| `BAIDU_API_KEY` | 百度AI 宠物识别 | [百度AI开放平台](https://ai.baidu.com/) |
| `BAIDU_SECRET_KEY` | 百度AI 密钥 | 同上 |
| `LLM_API_KEY` | 大语言模型 API Key | [OpenAI](https://platform.openai.com/) / 通义千问 |

> 不配置 API Key 也能运行，系统会自动使用模拟数据。

## 🧠 操作系统原理应用

本项目在设计过程中深度融合了操作系统核心原理：

| OS 知识点 | 产品中的体现 |
|-----------|-------------|
| 进程与线程管理 | 线程池处理并发请求、生产者-消费者模型 |
| 调度算法 | 多级反馈队列（MLFQ）、轮转法（Round Robin） |
| 内存管理 | 分页思想处理大图、三级缓存、LRU/LFU 淘汰策略 |
| 文件系统 | 分层目录存储、缓冲区设计、I/O 调度 |
| 同步与互斥 | 互斥锁、信号量、读写锁、死锁预防 |

## 👥 团队分工

| 成员 | 角色 | 职责 |
|------|------|------|
| 成员A | 产品设计 + 前端开发 | 需求分析、UI/UX 设计、微信小程序开发 |
| 成员B | 后端开发 + AI 集成 | 系统架构、后端服务、AI 模型集成、OS 实践 |

## 📄 开源协议

本项目采用 MIT 协议开源。

---

**PetPal —— 懂你的毛孩子** 🐾
