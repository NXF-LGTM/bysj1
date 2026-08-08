#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LSTM 台风预测模型 - 独立训练脚本
自动生成时间: 2026-05-17 14:45:11
"""

import os
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt

# ============================================================
# 硬编码配置（从algorithm.json自动生成）
# ============================================================

# 路径推导（文件位于 backend/ml/training/train/script/lstm.py → 上4层 = backend/）
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))  # backend/ml/training/train/script
TRAINING_ROOT = os.path.dirname(os.path.dirname(_SCRIPT_DIR))  # backend/ml/training
BACKEND_ROOT = os.path.dirname(os.path.dirname(TRAINING_ROOT)) # backend/

# 数据配置
CSV_PATH = os.path.join(BACKEND_ROOT, "storage", "datasets", "raw", "processed", "train.csv")
LABEL_COLUMNS = ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES']
SEQUENCE_LENGTH = 5
IMPORTANT_FEATURES = ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR']

# 模型配置
HIDDEN_SIZE = 128
NUM_EPOCHS = 200
LEARNING_RATE = 0.001
TEST_SIZE = 0.2
VAL_SIZE = 0.1
RANDOM_STATE = 42

# 输出路径
MODEL_OUTPUT_DIR = os.path.join(TRAINING_ROOT, "train", "models")
RUNS_OUTPUT_DIR = os.path.join(BACKEND_ROOT, "storage", "runs", "algorithm-level", "analysis")

# ============================================================

# 设置中文显示
plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False


class LSTMModel(nn.Module):
    """LSTM模型"""
    def __init__(self, input_size, hidden_size=HIDDEN_SIZE, output_size=4):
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


class Trainer:
    """训练器"""
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"使用设备: {self.device}")
        
        # 创建两个标准化器：一个用于特征，一个用于标签
        self.feature_scaler = StandardScaler()
        self.label_scaler = StandardScaler()
        
        self.train_losses = []
        self.val_losses = []
        
        self.X_train = None
        self.X_val = None
        self.X_test = None
        self.y_train = None
        self.y_val = None
        self.y_test = None
    
    def load_data(self):
        """加载数据"""
        print(f"加载数据: {CSV_PATH}")
        
        if not os.path.exists(CSV_PATH):
            raise FileNotFoundError(f"数据文件不存在: {CSV_PATH}")
        
        self.data = pd.read_csv(CSV_PATH)
        print(f"数据形状: {self.data.shape}")
        
        # 经度转换
        if 'LON' in self.data.columns and self.data['LON'].max() > 180:
            self.data['LON'] = self.data['LON'].apply(
                lambda x: x - 360 if x > 180 else x
            )
            print("经度已转换")
        
        # 处理缺失值
        for col in IMPORTANT_FEATURES + LABEL_COLUMNS:
            if col in self.data.columns:
                self.data[col] = self.data[col].ffill().bfill().fillna(0)
        
        # 按台风ID分组排序（确保时序正确）
        if 'SID' in self.data.columns:
            self.data = self.data.sort_values(['SID', 'ISO_TIME'])
            print("已按台风ID和时间排序")
        
        # 提取特征和标签
        X = self.data[IMPORTANT_FEATURES].astype(float)
        y = self.data[LABEL_COLUMNS].astype(float)
        
        # 标准化特征
        X_scaled = self.feature_scaler.fit_transform(X)
        print(f"特征标准化完成，均值: {self.feature_scaler.mean_[:2]}...")
        
        # 标准化标签（关键修复！）
        y_scaled = self.label_scaler.fit_transform(y)
        print(f"标签标准化完成，均值: {self.label_scaler.mean_}, 标准差: {self.label_scaler.scale_}")
        
        # 构建序列
        sequences = []
        targets = []
        for i in range(len(X_scaled) - SEQUENCE_LENGTH):
            sequences.append(X_scaled[i:i + SEQUENCE_LENGTH])
            targets.append(y_scaled[i + SEQUENCE_LENGTH])  # 使用标准化的标签
        
        X_seq = np.array(sequences)
        y_seq = np.array(targets)
        print(f"序列形状: X={X_seq.shape}, y={y_seq.shape}")
        
        # 划分数据集
        X_train_val, X_test, y_train_val, y_test = train_test_split(
            X_seq, y_seq, test_size=TEST_SIZE, random_state=RANDOM_STATE
        )
        
        val_ratio = VAL_SIZE / (1 - TEST_SIZE)
        X_train, X_val, y_train, y_val = train_test_split(
            X_train_val, y_train_val, test_size=val_ratio, random_state=RANDOM_STATE
        )
        
        self.X_train = torch.FloatTensor(X_train).to(self.device)
        self.X_val = torch.FloatTensor(X_val).to(self.device)
        self.X_test = torch.FloatTensor(X_test).to(self.device)
        self.y_train = torch.FloatTensor(y_train).to(self.device)
        self.y_val = torch.FloatTensor(y_val).to(self.device)
        self.y_test = torch.FloatTensor(y_test).to(self.device)
        
        print(f"训练集: {self.X_train.shape}")
        print(f"验证集: {self.X_val.shape}")
        print(f"测试集: {self.X_test.shape}")
    
    def train(self, model):
        """训练模型"""
        print("\n开始训练...")
        
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)
        
        # 修复：移除 verbose 参数（PyTorch 新版本不支持）
        scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
            optimizer, mode='min', factor=0.5, patience=10
        )
        
        model.train()
        best_val_loss = float('inf')
        patience_counter = 0
        patience = 20
        best_model_state = None
        
        for epoch in range(NUM_EPOCHS):
            # 训练
            model.train()
            optimizer.zero_grad()
            outputs = model(self.X_train)
            train_loss = criterion(outputs, self.y_train)
            
            if torch.isnan(train_loss) or torch.isinf(train_loss):
                print(f"Epoch {epoch+1}: 损失值为 NaN，停止训练")
                break
            
            train_loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            
            # 验证
            model.eval()
            with torch.no_grad():
                val_outputs = model(self.X_val)
                val_loss = criterion(val_outputs, self.y_val)
            
            self.train_losses.append(train_loss.item())
            self.val_losses.append(val_loss.item())
            
            # 学习率调度
            scheduler.step(val_loss)
            
            # 早停检查
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                patience_counter = 0
                # 保存最佳模型
                best_model_state = model.state_dict().copy()
            else:
                patience_counter += 1
            
            if (epoch + 1) % 10 == 0:
                current_lr = optimizer.param_groups[0]['lr']
                print(f"Epoch [{epoch + 1}/{NUM_EPOCHS}], "
                      f"Train Loss: {train_loss.item():.6f}, "
                      f"Val Loss: {val_loss.item():.6f}, "
                      f"LR: {current_lr:.6f}")
            
            if patience_counter >= patience:
                print(f"早停于 Epoch {epoch + 1}，最佳验证损失: {best_val_loss:.6f}")
                # 恢复最佳模型
                if best_model_state is not None:
                    model.load_state_dict(best_model_state)
                break
    
    def evaluate(self, model):
        """评估模型（输出原始尺度）"""
        model.eval()
        with torch.no_grad():
            y_pred_scaled = model(self.X_test)
            
            # 反向转换到原始尺度
            y_pred = self.label_scaler.inverse_transform(y_pred_scaled.cpu().numpy())
            y_true = self.label_scaler.inverse_transform(self.y_test.cpu().numpy())
            
            # 计算指标（原始尺度）
            mse = np.mean((y_pred - y_true) ** 2)
            rmse = np.sqrt(mse)
            mae = np.mean(np.abs(y_pred - y_true))
            
            print(f"\n模型评估指标（原始尺度）:")
            print(f"  均方误差 (MSE): {mse:.6f}")
            print(f"  均方根误差 (RMSE): {rmse:.6f}")
            print(f"  平均绝对误差 (MAE): {mae:.6f}")
            
            print(f"\n各输出维度 MAE（原始尺度）:")
            for i, col in enumerate(LABEL_COLUMNS):
                mae_i = np.mean(np.abs(y_pred[:, i] - y_true[:, i]))
                if col == 'WMO_PRES':
                    print(f"  {col}: {mae_i:.2f} hPa")
                elif col == 'WMO_WIND':
                    print(f"  {col}: {mae_i:.2f} 节")
                elif col == 'LAT':
                    print(f"  {col}: {mae_i:.4f} °")
                elif col == 'LON':
                    print(f"  {col}: {mae_i:.4f} °")
                else:
                    print(f"  {col}: {mae_i:.6f}")
    
    def save_model(self, model):
        """保存模型"""
        model_dir = MODEL_OUTPUT_DIR
        os.makedirs(model_dir, exist_ok=True)
        
        model_path = os.path.join(model_dir, "lstm.pth")
        torch.save({
            'model_state_dict': model.state_dict(),
            'model_config': {
                'input_size': len(IMPORTANT_FEATURES),
                'hidden_size': HIDDEN_SIZE,
                'output_size': len(LABEL_COLUMNS),
            },
            'feature_scaler': self.feature_scaler,
            'label_scaler': self.label_scaler,
            'important_features': IMPORTANT_FEATURES,
            'label_cols': LABEL_COLUMNS,
            'sequence_length': SEQUENCE_LENGTH,
        }, model_path)
        print(f"模型已保存: {model_path}")
    
    def plot_loss(self):
        """绘制损失曲线"""
        plt.figure(figsize=(12, 5))
        
        # 训练损失
        plt.subplot(1, 2, 1)
        plt.plot(self.train_losses, label="训练损失", color='blue')
        plt.plot(self.val_losses, label="验证损失", color='red')
        plt.title("训练损失曲线")
        plt.xlabel("训练轮次")
        plt.ylabel("损失值 (MSE)")
        plt.legend()
        plt.grid(True)
        plt.yscale('log')
        
        # 最近50轮
        plt.subplot(1, 2, 2)
        recent_epochs = min(50, len(self.train_losses))
        if recent_epochs > 0:
            plt.plot(range(len(self.train_losses)-recent_epochs, len(self.train_losses)), 
                    self.train_losses[-recent_epochs:], label="训练损失", color='blue')
            plt.plot(range(len(self.val_losses)-recent_epochs, len(self.val_losses)), 
                    self.val_losses[-recent_epochs:], label="验证损失", color='red')
            plt.title(f"最近 {recent_epochs} 轮损失")
            plt.xlabel("训练轮次")
            plt.ylabel("损失值 (MSE)")
            plt.legend()
            plt.grid(True)
        
        plt.tight_layout()
        
        runs_dir = RUNS_OUTPUT_DIR
        os.makedirs(runs_dir, exist_ok=True)
        
        save_path = os.path.join(runs_dir, "lstm_loss_curve.png")
        plt.savefig(save_path, dpi=150)
        plt.close()
        print(f"损失曲线已保存: {save_path}")
    
    def run(self):
        """运行训练"""
        print("=" * 60)
        print("LSTM 台风预测模型训练")
        print("=" * 60)
        
        self.load_data()
        
        input_size = len(IMPORTANT_FEATURES)
        model = LSTMModel(input_size).to(self.device)
        print(f"模型参数量: {sum(p.numel() for p in model.parameters()):,}")
        
        self.train(model)
        self.evaluate(model)
        self.plot_loss()
        self.save_model(model)
        
        print("\n训练完成！")
        return model


if __name__ == "__main__":
    trainer = Trainer()
    model = trainer.run()