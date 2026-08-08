# 台风预测系统 - 一键部署包

## 环境要求

运行 `setup.bat` 之前请先安装：

| 工具 | 版本 | 下载地址 |
|------|------|----------|
| Python | 3.12+ | https://www.python.org/downloads/ |
| Node.js | 18+ | https://nodejs.org/ |

> `uv`（Python 包管理器）如果没有安装，`setup.bat` 会自动安装。

> **磁盘空间**：安装过程会下载约 10GB 依赖（主要是 PyTorch CUDA），请确保至少 **15GB 可用空间**。

## 快速开始

### 第一步：初始化环境（仅首次）
双击 `setup.bat`，等待完成（根据网速不同，约需 15-40 分钟）。

### 第二步：启动系统
双击 `start.bat`，自动启动前后端：
- **前端页面**：http://127.0.0.1:12341
- **后端接口**：http://127.0.0.1:12340

### 第三步：登录
- **用户名**：`admin`
- **密码**：`admin`

## 项目结构

```
├── algorithm/    机器学习算法（PyTorch, scikit-learn, LightGBM）
├── server/       Django REST API 后端（端口 12340）
├── web/          Vue.js 前端（端口 12341）
├── dataset/      数据集文件
├── prediction/   模型预测输出
├── runs/         训练运行产物
├── visual/       可视化工具
├── setup.bat     一键环境安装脚本
└── start.bat     一键启动脚本
```

## 常见问题

- **`uv sync` 报错**：项目默认使用清华 PyPI 镜像。如果在国外，请编辑各目录下的 `pyproject.toml`，删除 `[[tool.uv.index]]` 配置段。
- **端口被占用**：编辑 `start.bat`，修改 12340 / 12341 端口号。
- **数据库问题**：删除 `server/db.sqlite3`，重新执行 `setup.bat` 中的步骤 5-7。
- **百度翻译 API 不可用**：`.env` 文件中的 API Key 为共享密钥，如失效请自行申请（https://fanyi-api.baidu.com/）。
