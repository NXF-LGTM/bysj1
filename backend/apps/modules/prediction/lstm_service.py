#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LSTM 台风预测服务"""

import os
import sys
import torch
import torch.nn as nn
import numpy as np
from datetime import datetime

# 使用相对路径（从当前文件找项目根目录）
# 文件位于: backend/apps/modules/prediction/lstm_service.py
# 往上 3 层 = backend/
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))            # backend/apps/modules/prediction
BACKEND_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))  # backend/

# 默认模型权重（优先完整版训练权重，带配置与标准化器）
MODEL_CANDIDATES = [
    os.path.join(BACKEND_ROOT, 'ml', 'model-assets', '_duplicates-pending-review', '02_algorithm-train', 'lstm.pth'),
    os.path.join(BACKEND_ROOT, 'ml', 'model-assets', '_duplicates-pending-review', '01_top-level-train', 'lstm.pth'),
    os.path.join(BACKEND_ROOT, 'ml', 'model-assets', '_duplicates-pending-review', '03_algorithm-dataset-train', 'lstm.pth'),
]

MODEL_PATH = next((p for p in MODEL_CANDIDATES if os.path.exists(p)), MODEL_CANDIDATES[0])

print(f"[LSTM] 后端根目录: {BACKEND_ROOT}")
print(f"[LSTM] 模型候选: {MODEL_CANDIDATES}")
print(f"[LSTM] 选用模型路径: {MODEL_PATH}")
print(f"[LSTM] 文件存在: {os.path.exists(MODEL_PATH)}")


class LSTMModel(nn.Module):
    """LSTM模型结构（与训练时一致）"""
    def __init__(self, input_size, hidden_size=128, output_size=4):
        super(LSTMModel, self).__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, output_size)
        self.dropout = nn.Dropout(0.2)
    
    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        last_hidden = lstm_out[:, -1, :]
        last_hidden = self.dropout(last_hidden)
        out = self.fc(last_hidden)
        return out


class LSTMPredictor:
    """LSTM 台风预测器"""
    
    def __init__(self, model_path=MODEL_PATH):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        self.feature_scaler = None
        self.label_scaler = None
        self.important_features = None
        self.label_cols = None
        self.sequence_length = None
        
        print(f"[LSTM] 初始化，模型路径: {model_path}")
        
        if os.path.exists(model_path):
            self.load_model(model_path)
        else:
            print(f"[LSTM] 模型文件不存在: {model_path}")
    
    def load_model(self, model_path):
        """加载训练好的模型"""
        print(f"[LSTM] 开始加载模型...")
        checkpoint = torch.load(model_path, map_location=self.device, weights_only=False)
        
        # 获取配置
        self.important_features = checkpoint.get('important_features', [
            'LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR'
        ])
        self.label_cols = checkpoint.get('label_cols', ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES'])
        self.sequence_length = checkpoint.get('sequence_length', 5)
        
        # 创建模型
        input_size = len(self.important_features)
        self.model = LSTMModel(input_size).to(self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.eval()
        
        # 加载标准化器
        self.feature_scaler = checkpoint.get('feature_scaler')
        self.label_scaler = checkpoint.get('label_scaler')
        
        print(f"[LSTM] 模型加载成功! 输入特征数={input_size}, 序列长度={self.sequence_length}")
    
    def normalize_lon(self, lon):
        """经度转换 0-360 -> -180-180"""
        if lon > 180:
            return lon - 360
        return lon
    
    def prepare_sequence(self, history_points):
        """准备 LSTM 输入序列"""
        if len(history_points) < self.sequence_length:
            print(f"[LSTM] 历史点不足: {len(history_points)} < {self.sequence_length}")
            return None
        
        # 取最后 sequence_length 个点
        last_points = history_points[-self.sequence_length:]
        
        # 构建特征
        sequence = []
        for p in last_points:
            row = [
                p.get('lat', 0),
                self.normalize_lon(p.get('lon', 0)),
                p.get('wind', 50),
                p.get('pressure', 1000),
                p.get('dist2land', 500),
                p.get('storm_speed', 10),
                p.get('storm_dir', 270)
            ]
            sequence.append(row)
        
        sequence = np.array(sequence, dtype=np.float32)
        
        # 标准化
        if self.feature_scaler:
            sequence_scaled = self.feature_scaler.transform(sequence.reshape(-1, len(self.important_features)))
            sequence_scaled = sequence_scaled.reshape(self.sequence_length, -1)
        else:
            sequence_scaled = sequence
        
        return sequence_scaled
    
    def predict_next(self, history_points):
        """预测下一个点（6小时后）"""
        if self.model is None:
            print("[LSTM] 模型未加载")
            return None
        
        sequence = self.prepare_sequence(history_points)
        if sequence is None:
            return None
        
        # 转换为 tensor
        input_tensor = torch.FloatTensor(sequence).unsqueeze(0).to(self.device)
        
        # 预测
        with torch.no_grad():
            prediction_scaled = self.model(input_tensor)
        
        # 反标准化
        if self.label_scaler:
            prediction = self.label_scaler.inverse_transform(prediction_scaled.cpu().numpy())[0]
        else:
            prediction = prediction_scaled.cpu().numpy()[0]
        
        result = {
            'lat': float(prediction[0]),
            'lon': float(prediction[1]),
            'wind': float(prediction[2]),
            'pressure': float(prediction[3])
        }
        
        return result
    
    def predict_future(self, history_points, steps=8):
        """递归预测未来多个点（每个点6小时）"""
        if self.model is None:
            return None
        
        results = []
        current_history = list(history_points)
        
        for step in range(steps):
            next_point = self.predict_next(current_history)
            if next_point is None:
                break
            
            forecast_hour = (step + 1) * 6
            results.append({
                'forecast_hour': forecast_hour,
                'lat': next_point['lat'],
                'lon': next_point['lon'],
                'wind_speed': next_point['wind'],
                'pressure': next_point['pressure']
            })
            
            # 将预测点加入历史用于下一步预测
            current_history.append({
                'lat': next_point['lat'],
                'lon': next_point['lon'],
                'wind': next_point['wind'],
                'pressure': next_point['pressure'],
                'iso_time': datetime.now(),
                'dist2land': 500,
                'storm_speed': 10,
                'storm_dir': 270
            })
        
        return results


# 全局实例
_predictor = None

def get_predictor():
    """获取预测器单例"""
    global _predictor
    if _predictor is None:
        _predictor = LSTMPredictor()
    return _predictor