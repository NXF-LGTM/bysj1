#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
services/prediction_service.py — LSTM 台风预测服务（生产版）
模型资产统一存放：backend/algorithm/models/lstm.pth

注意：torch / nn 在模块级别使用惰性导入，避免 Django 启动时因缺少 torch 而失败。
"""
import os
import numpy as np
from datetime import datetime

# 计算后端根目录：backend/services/prediction_service.py → 往上 1 层 = backend/
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_ROOT = os.path.dirname(SCRIPT_DIR)

# 生产模型路径
MODEL_PATH = os.path.join(BACKEND_ROOT, 'algorithm', 'models', 'lstm.pth')

# 惰性导入 torch（模型实际使用时才 import，不影响 Django 启动/检查）
class LSTMModel:
    """LSTM 模型结构（与训练时一致，惰性创建）"""
    _cls = None

    @classmethod
    def _build(cls):
        if cls._cls is None:
            import torch.nn as nn
            class _LSTMModel(nn.Module):
                def __init__(self, input_size, hidden_size=128, output_size=4):
                    super().__init__()
                    self.lstm = nn.LSTM(input_size, hidden_size, batch_first=True)
                    self.fc = nn.Linear(hidden_size, output_size)
                    self.dropout = nn.Dropout(0.2)

                def forward(self, x):
                    lstm_out, _ = self.lstm(x)
                    last_hidden = lstm_out[:, -1, :]
                    last_hidden = self.dropout(last_hidden)
                    return self.fc(last_hidden)
            cls._cls = _LSTMModel
        return cls._cls

    def __new__(cls, *args, **kwargs):
        return cls._build()(*args, **kwargs)


class LSTMPredictor:
    """LSTM 台风预测器（惰性加载 torch）"""

    def __init__(self, model_path=MODEL_PATH):
        import torch
        self._torch = torch
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        self.feature_scaler = None
        self.label_scaler = None
        self.important_features = None
        self.label_cols = None
        self.sequence_length = None

        print(f"[LSTM] 后端根目录: {BACKEND_ROOT}")
        print(f"[LSTM] 选用模型路径: {model_path}")
        print(f"[LSTM] 文件存在: {os.path.exists(model_path)}")
        if os.path.exists(model_path):
            self.load_model(model_path)
        else:
            print(f"[LSTM] 模型文件不存在: {model_path}")

    def load_model(self, model_path):
        """加载训练好的模型（含配置+标准化器）"""
        print(f"[LSTM] 开始加载模型...")
        checkpoint = self._torch.load(model_path, map_location=self.device, weights_only=False)
        self.important_features = checkpoint.get('important_features', [
            'LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR'
        ])
        self.label_cols = checkpoint.get('label_cols', ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES'])
        self.sequence_length = checkpoint.get('sequence_length', 5)

        input_size = len(self.important_features)
        self.model = LSTMModel(input_size).to(self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.eval()

        self.feature_scaler = checkpoint.get('feature_scaler')
        self.label_scaler = checkpoint.get('label_scaler')

        print(f"[LSTM] 模型加载成功! 输入特征数={input_size}, 序列长度={self.sequence_length}")

    @staticmethod
    def normalize_lon(lon):
        if lon > 180:
            return lon - 360
        return lon

    def prepare_sequence(self, history_points):
        if len(history_points) < self.sequence_length:
            print(f"[LSTM] 历史点不足: {len(history_points)} < {self.sequence_length}")
            return None
        last_points = history_points[-self.sequence_length:]
        sequence = []
        for p in last_points:
            row = [
                p.get('lat', 0),
                self.normalize_lon(p.get('lon', 0)),
                p.get('wmo_wind', p.get('wind', 50)),
                p.get('wmo_pres', p.get('pressure', 1000)),
                p.get('dist2land', 500),
                p.get('storm_speed', 10),
                p.get('storm_dir', 270),
            ]
            sequence.append(row)
        sequence = np.array(sequence, dtype=np.float32)
        if self.feature_scaler:
            sequence_scaled = self.feature_scaler.transform(
                sequence.reshape(-1, len(self.important_features))
            )
            sequence_scaled = sequence_scaled.reshape(self.sequence_length, -1)
            return sequence_scaled
        return sequence

    def predict_next(self, history_points):
        """预测下一个点（6 小时后）"""
        if self.model is None:
            print("[LSTM] 模型未加载")
            return None
        sequence = self.prepare_sequence(history_points)
        if sequence is None:
            return None
        input_tensor = self._torch.FloatTensor(sequence).unsqueeze(0).to(self.device)
        with self._torch.no_grad():
            prediction_scaled = self.model(input_tensor)
        if self.label_scaler:
            prediction = self.label_scaler.inverse_transform(prediction_scaled.cpu().numpy())[0]
        else:
            prediction = prediction_scaled.cpu().numpy()[0]
        return {
            'lat': float(prediction[0]),
            'lon': float(prediction[1]),
            'wind': float(prediction[2]),
            'pressure': float(prediction[3]),
        }

    def predict_future(self, history_points, steps=8):
        """递归预测未来多个点（每步 6 小时）"""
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
                'pressure': next_point['pressure'],
            })
            current_history.append({
                'lat': next_point['lat'],
                'lon': next_point['lon'],
                'wmo_wind': next_point['wind'],
                'wmo_pres': next_point['pressure'],
                'iso_time': datetime.now(),
                'dist2land': 500,
                'storm_speed': 10,
                'storm_dir': 270,
            })
        return results


_predictor = None


def get_predictor():
    global _predictor
    if _predictor is None:
        _predictor = LSTMPredictor()
    return _predictor
