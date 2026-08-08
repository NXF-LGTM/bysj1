# LSTM 台风路径与强度预测模型

## 1. 模型概述

### 1.1 模型简介
本模型采用**长短期记忆网络（Long Short-Term Memory, LSTM）**对台风路径和强度进行预测。LSTM是一种特殊的循环神经网络（RNN），专门设计用于解决传统RNN在处理长序列数据时的梯度消失和梯度爆炸问题。

### 1.2 应用场景
- 台风路径预测（经纬度）
- 台风强度预测（风速、气压）
- 台风灾害预警和风险评估

## 2. 模型架构

### 2.1 网络结构
```
输入层 (7个特征)
    ↓
LSTM层 (隐藏单元数: 128)
    ↓
Dropout层 (dropout率: 0.2)
    ↓
全连接层 (输出: 4个值)
    ↓
输出层 (LAT, LON, WMO_WIND, WMO_PRES)
```

### 2.2 模型参数
| 参数 | 值 |
|------|-----|
| 输入维度 | 7 |
| LSTM隐藏单元数 | 128 |
| 输出维度 | 4 |
| Dropout比率 | 0.2 |
| 总参数量 | 约70,660 |

### 2.3 核心公式

**LSTM单元更新公式：**

$$f_t = \sigma(W_f \cdot [h_{t-1}, x_t] + b_f)$$
$$i_t = \sigma(W_i \cdot [h_{t-1}, x_t] + b_i)$$
$$\tilde{C}_t = \tanh(W_C \cdot [h_{t-1}, x_t] + b_C)$$
$$C_t = f_t * C_{t-1} + i_t * \tilde{C}_t$$
$$o_t = \sigma(W_o \cdot [h_{t-1}, x_t] + b_o)$$
$$h_t = o_t * \tanh(C_t)$$

其中：
- $f_t$: 遗忘门，控制遗忘历史信息的程度
- $i_t$: 输入门，控制新信息的写入程度
- $C_t$: 细胞状态，保存长期记忆
- $o_t$: 输出门，控制输出信息的程度

## 3. 输入输出

### 3.1 输入特征
| 特征 | 说明 | 单位 |
|------|------|------|
| LAT | 纬度 | 度 |
| LON | 经度 | 度 |
| WMO_WIND | 风速 | 节(kt) |
| WMO_PRES | 气压 | 百帕(hPa) |
| DIST2LAND | 离岸距离 | 公里(km) |
| STORM_SPEED | 移动速度 | 公里/小时 |
| STORM_DIR | 移动方向 | 度 |

### 3.2 输出目标
| 目标 | 说明 | 单位 |
|------|------|------|
| LAT | 预测纬度 | 度 |
| LON | 预测经度 | 度 |
| WMO_WIND | 预测风速 | 节(kt) |
| WMO_PRES | 预测气压 | 百帕(hPa) |

### 3.3 数据预处理
- **经度转换**: 将0-360°转换为-180-180°
- **缺失值填充**: 前向填充 + 后向填充
- **特征标准化**: StandardScaler (均值0，标准差1)
- **标签标准化**: StandardScaler (均值0，标准差1)
- **序列构建**: 滑动窗口 (窗口大小=5)

## 4. 训练配置

### 4.1 超参数
| 参数 | 值 |
|------|-----|
| 序列长度 | 5 (30小时) |
| 预测步长 | 1 (6小时) |
| 训练轮数 | 200 |
| 学习率 | 0.001 |
| 批量大小 | 32 |
| 优化器 | Adam |
| 损失函数 | MSELoss |
| 梯度裁剪 | max_norm=1.0 |

### 4.2 训练策略
- **早停**: 验证损失20轮未改善则停止
- **学习率衰减**: 自适应调整
- **梯度裁剪**: 防止梯度爆炸

## 5. 模型评估

### 5.1 评估指标

**均方误差 (MSE)**
$$MSE = \frac{1}{n}\sum_{i=1}^{n}(y_i - \hat{y}_i)^2$$

**均方根误差 (RMSE)**
$$RMSE = \sqrt{MSE}$$

**平均绝对误差 (MAE)**
$$MAE = \frac{1}{n}\sum_{i=1}^{n}|y_i - \hat{y}_i|$$

**决定系数 (R²)**
$$R^2 = 1 - \frac{\sum_{i=1}^{n}(y_i - \hat{y}_i)^2}{\sum_{i=1}^{n}(y_i - \bar{y})^2}$$

## 6. 模型文件

| 文件 | 路径 | 说明 |
|------|------|------|
| 模型权重 | `algorithm/train/models/lstm.pth` | PyTorch模型参数 |
| 模型配置 | `algorithm/train/models/model_config.json` | 模型配置信息 |
| 预测结果 | `runs/analysis/predictions.csv` | 测试集预测结果 |
| 损失曲线 | `runs/analysis/lstm_loss_curve.png` | 训练损失曲线 |

## 7. 使用方法

### 7.1 训练模型
```bash
cd algorithm/main
python train.py
```

### 7.2 预测示例
```python
# 准备输入序列
input_sequence = [...]  # 历史7个特征数据

# 预测
prediction = predict_next_step(model, scaler, input_sequence)
print(f"预测结果: {prediction}")
```

---
*本文档生成时间: 2026-05-20 21:11:36*
