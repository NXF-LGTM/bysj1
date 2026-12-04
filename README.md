# 🌪️ 基于 LSTM 的台风路径与强度分析及预测系统

> Typhoon Track & Intensity Analysis and Prediction System Based on LSTM

## 项目简介

本项目是一个集**台风数据管理、气象数据分析、LSTM 深度学习预测**于一体的台风预测平台。系统采用前后端分离架构，支持台风历史轨迹可视化、多台风对比分析、LSTM 模型路径与强度预测、模型精度评估等功能。

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | Django + Django REST Framework |
| 深度学习 | PyTorch（LSTM 模型） |
| 数据处理 | NumPy, Pandas, Scikit-learn |
| 前端框架 | Vue 3（Composition API）+ Vite |
| 状态管理 | Pinia |
| 可视化 | ECharts |
| 数据库 | SQLite |
| API 文档 | drf-yasg（Swagger / ReDoc） |

## 环境要求

- **Python** 3.11+
- **Node.js** 18+
- **操作系统** Windows / Linux / macOS

## 快速开始

### 一键启动（推荐）

```bash
python start.py
```

脚本自动完成：创建虚拟环境 → 安装依赖 → 数据库初始化 → 启动后端 → 启动前端。

### 其他启动模式

```bash
python start.py --quick    # 快速启动（跳过数据库初始化）
python start.py --init     # 仅初始化数据库，不启动服务
python start.py --setup    # 仅搭建环境（venv + pip install）
```

### 访问地址

| 服务 | 地址 |
|------|------|
| 前端页面 | `http://127.0.0.1:12341` |
| 后端 API | `http://127.0.0.1:12340/api/` |
| Swagger 文档 | `http://127.0.0.1:12340/swagger/` |
| ReDoc 文档 | `http://127.0.0.1:12340/redoc/` |

### 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | `admin` | `admin` |

## 项目结构

```
bysj/
├── start.py                 # 一键启动脚本（自动创建 venv + 安装依赖 + 启动）
├── requirements.txt         # Python 依赖清单
├── start.bat                # Windows 批处理辅助脚本
├── setup.bat                # Windows 环境搭建脚本
├── README.md                # 项目总览（本文件）
├── doc/                     # 项目文档
│   ├── API.md               # 接口文档
│   ├── DATABASE.md          # 数据库设计
│   ├── ALGORITHM.md         # 算法模型说明
│   ├── DEPLOY.md            # 部署文档
│   ├── FRONTEND.md          # 前端架构
│   └── DEVELOPMENT.md       # 开发规范
├── backend/                 # Django 后端
│   ├── manage.py            # Django 管理入口
│   ├── config/              # Django 配置（settings, urls, wsgi, asgi）
│   ├── api/                 # API 层（视图、序列化器、路由）
│   ├── database/            # 数据层（ORM 模型、数据查询、管理命令）
│   ├── services/            # 业务逻辑（LSTM 预测服务、模型评估服务）
│   ├── algorithm/           # 算法模块（LSTM 训练、数据清洗、特征工程、Pipeline）
│   ├── scripts/             # 脚本目录
│   └── storage/             # 持久化存储（数据集、模型、评估结果、数据库）
├── frontend/                # Vue 3 前端
│   ├── src/
│   │   ├── views/           # 页面组件
│   │   │   ├── LoginView.vue               # 登录/注册页
│   │   │   ├── HomeView.vue                # 用户主页（侧边栏导航）
│   │   │   ├── HomeAnalysisView.vue        # 数据分析
│   │   │   ├── HomePredictResultView.vue   # 预测结果展示
│   │   │   ├── HomeModelEvaluationView.vue # 模型评估
│   │   │   ├── AdminView.vue               # 管理员后台
│   │   │   ├── AdminUsersView.vue          # 用户管理
│   │   │   └── AdminDatasetView.vue        # 数据集管理
│   │   ├── stores/          # Pinia 状态管理（userStore, languageStore）
│   │   ├── router/          # Vue Router 路由配置
│   │   ├── utils/           # HTTP 客户端（Axios 封装）
│   │   └── assets/          # 静态资源（logo, CSS）
│   └── package.json
└── test/                    # 测试用例（Python + Vitest）
```

## 功能模块

### 数据分析
- 台风历史轨迹地图可视化
- 台风强度、频率等统计图表
- 数据集字段查询与筛选

### 预测结果展示
- LSTM 模型 6/12/18/24/36/48 小时路径与强度预测
- 预测轨迹与实际轨迹对比
- 预测历史记录查询

### 模型评估
- 多维度评估指标（MSE, RMSE, MAE, R², MAPE）
- 误差分布直方图与散点图
- 多台风对比分析

### 管理后台（管理员）
- 用户管理（增删改查）
- 数据集管理
- 数据分析 / 预测结果 / 模型评估（同普通用户）
