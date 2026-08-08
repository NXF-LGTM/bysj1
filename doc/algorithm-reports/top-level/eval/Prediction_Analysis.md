# 台风预测结果分析报告

## 1. 预测概览

### 1.1 基本信息
- 预测模型: LSTM (长短期记忆网络)
- 预测步长: 6小时
- 输入序列长度: 5个时间步 (30小时历史数据)

## 2. 预测结果文件

| 文件 | 路径 | 说明 |
|------|------|------|
| 预测结果CSV | `runs/analysis/predictions.csv` | 所有测试集预测结果 |
| 统计报告 | `runs/analysis/prediction_report.txt` | 详细统计信息 |
| 按台风结果 | `runs/analysis/by_typhoon/` | 各台风单独预测结果 |

## 3. 预测结果字段说明

| 字段 | 说明 |
|------|------|
| typhoon_id | 台风ID |
| typhoon_name | 台风名称 |
| timestamp | 预测时间点 |
| forecast_hour | 预测小时数 |
| pred_LAT/pred_LON | 预测位置 |
| pred_WMO_WIND | 预测风速 |
| pred_WMO_PRES | 预测气压 |
| true_* | 真实值 |
| error_* | 预测误差 |
| abs_error_* | 绝对误差 |

## 4. 使用建议

1. **查看总体结果**: 打开 `predictions.csv` 查看所有预测
2. **查看单个台风**: 进入 `by_typhoon/` 目录查看各台风详细结果
3. **查看统计**: 打开 `prediction_report.txt` 查看误差统计

---
*报告生成时间: 2026-05-20 21:11:36*
