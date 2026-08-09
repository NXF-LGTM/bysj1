# API 接口文档

> 后端服务地址：`http://127.0.0.1:12340`
> 交互式文档：`/swagger/` | 可读文档：`/redoc/`

## 通用约定

- 所有接口前缀：`/api/`
- 请求体格式：JSON（`Content-Type: application/json`）
- 响应格式：`{ "code": 200, "message": "success", "data": ... }`
- 登录后前端通过 `X-Session-ID` 头携带会话标识

---

## 1. 用户模块 `/api/users/`

### 1.1 注册
```
POST /api/users/
```
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | ✓ | 用户名 |
| password | string | ✓ | 密码 |
| email | string | | 邮箱 |
| phone | string | | 手机号 |
| role | string | | 角色：`user` / `admin` |

### 1.2 登录
```
POST /api/users/login/
```
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | ✓ | 用户名 |
| password | string | ✓ | 密码 |

### 1.3 退出登录
```
POST /api/users/logout/
```

### 1.4 修改密码
```
POST /api/users/{id}/update_password/
```
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| old_password | string | ✓ | 旧密码 |
| new_password | string | ✓ | 新密码 |

### 1.5 用户 CRUD
```
GET    /api/users/           # 获取用户列表
GET    /api/users/{id}/      # 获取单个用户
PUT    /api/users/{id}/      # 更新用户信息
DELETE /api/users/{id}/      # 删除用户
```

---

## 2. 数据集模块 `/api/dataset/`

### 2.1 字段信息
```
GET /api/dataset/fields/
```
返回所有数据集字段的名称、类型、中文说明。

### 2.2 数据集 CRUD
```
GET    /api/dataset/          # 获取记录列表（支持分页、筛选）
POST   /api/dataset/          # 新增记录
GET    /api/dataset/{id}/     # 获取单条记录
PUT    /api/dataset/{id}/     # 更新记录
DELETE /api/dataset/{id}/     # 删除记录
```

### 2.3 地图数据
```
POST /api/dataset/map/
```
| 参数 | 说明 |
|------|------|
| name_original | 查询的分组字段（如 SID） |
| value_original | 查询的聚合值字段 |

### 2.4 图表数据
```
POST /api/dataset/chart/
```
| 参数 | 说明 |
|------|------|
| chart_type | 图表类型（line, bar, scatter, pie, table, wordcloud） |
| group | 分组字段 |
| name | 名称字段 |
| value | 值字段 |

### 2.5 预测记录
```
POST /api/dataset/save_prediction/   # 保存预测结果到数据库
GET  /api/dataset/predictions/       # 查询历史预测记录
```

---

## 3. 预测模块 `/api/prediction/`

### 3.1 台风列表
```
GET /api/prediction/typhoons/
```
返回数据库中所有独立台风 ID 和名称。

### 3.2 台风轨迹
```
GET /api/prediction/typhoons/{typhoon_id}/track/
```
返回指定台风的历史经纬度轨迹点。

### 3.3 台风统计
```
GET /api/prediction/statistics/
```
返回台风数量、频次分布等聚合统计数据。

### 3.4 台风对比
```
POST /api/prediction/typhoons/compare/
```
| 参数 | 类型 | 说明 |
|------|------|------|
| typhoon_id_1 | string | 第一个台风 ID |
| typhoon_id_2 | string | 第二个台风 ID |

### 3.5 模型评估
```
GET /api/prediction/evaluation/
```
返回 LSTM 模型在测试集上的评估结果（MSE, RMSE, MAE, R², MAPE）及可视化图表。

### 3.6 LSTM 预测
```
GET /api/prediction/lstm-predict/{typhoon_id}/
```
对指定台风执行 LSTM 多步预测（6, 12, 18, 24, 36, 48 小时），返回预测的经纬度、风速、气压。
