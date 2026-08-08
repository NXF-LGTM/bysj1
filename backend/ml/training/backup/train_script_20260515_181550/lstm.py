#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LSTM 台风预测模型 - 完整训练脚本
"""

import os
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

try:
    import matplotlib.pyplot as plt
    HAS_PLT = True
except ImportError:
    HAS_PLT = False


class LSTMModel(nn.Module):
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


class Trainer:
    def __init__(self, csv_path=None, label_columns=None, important_features=None,
                 test_size=0.2, val_size=0.1, random_state=42, sequence_length=5):
        self.csv_path = csv_path or "dataset/data/processed/data.csv"
        self.label_cols = label_columns or ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES']
        self.features = important_features or [
            'LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR'
        ]
        self.test_size = test_size
        self.val_size = val_size
        self.random_state = random_state
        self.sequence_length = sequence_length
        
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_dir = os.path.dirname(os.path.dirname(self.script_dir))
        
        os.makedirs(os.path.join(self.root_dir, "train", "models"), exist_ok=True)
        os.makedirs(os.path.join(self.root_dir, "runs", "analysis"), exist_ok=True)
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"使用设备: {self.device}")
        
        self.feature_scaler = StandardScaler()
        self.label_scaler = StandardScaler()
        self.train_losses = []
        self.val_losses = []
    
    def load_data(self):
        if not os.path.exists(self.csv_path):
            abs_path = os.path.join(self.root_dir, self.csv_path)
            if os.path.exists(abs_path):
                self.csv_path = abs_path
            else:
                raise FileNotFoundError(f"文件不存在: {self.csv_path}")
        
        print(f"\n加载数据: {self.csv_path}")
        df = pd.read_csv(self.csv_path)
        print(f"形状: {df.shape}")
        
        if 'LON' in df.columns:
            df['LON'] = df['LON'].apply(lambda x: x - 360 if x > 180 else x)
        
        for col in self.features + self.label_cols:
            if col in df.columns:
                df[col] = df[col].ffill().bfill().fillna(0)
        
        X = df[self.features].values.astype(np.float32)
        y = df[self.label_cols].values.astype(np.float32)
        
        X_scaled = self.feature_scaler.fit_transform(X)
        y_scaled = self.label_scaler.fit_transform(y)
        
        sequences, targets = [], []
        for i in range(len(X_scaled) - self.sequence_length):
            sequences.append(X_scaled[i:i+self.sequence_length])
            targets.append(y_scaled[i+self.sequence_length])
        
        X_seq = np.array(sequences)
        y_seq = np.array(targets)
        
        X_train, X_temp, y_train, y_temp = train_test_split(
            X_seq, y_seq, test_size=self.test_size+self.val_size, random_state=self.random_state
        )
        X_val, X_test, y_val, y_test = train_test_split(
            X_temp, y_temp, test_size=self.test_size/(self.test_size+self.val_size), random_state=self.random_state
        )
        
        self.X_train = torch.FloatTensor(X_train).to(self.device)
        self.X_val = torch.FloatTensor(X_val).to(self.device)
        self.X_test = torch.FloatTensor(X_test).to(self.device)
        self.y_train = torch.FloatTensor(y_train).to(self.device)
        self.y_val = torch.FloatTensor(y_val).to(self.device)
        self.y_test = torch.FloatTensor(y_test).to(self.device)
        
        self.y_test_raw = self.label_scaler.inverse_transform(y_test)
        
        print(f"训练集: {len(self.X_train)}, 验证集: {len(self.X_val)}, 测试集: {len(self.X_test)}")
    
    def train(self, model, criterion, optimizer, num_epochs):
        print("\n开始训练...")
        best_val_loss = float('inf')
        patience = 20
        patience_counter = 0
        
        for epoch in range(num_epochs):
            model.train()
            optimizer.zero_grad()
            loss = criterion(model(self.X_train), self.y_train)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            
            model.eval()
            with torch.no_grad():
                val_loss = criterion(model(self.X_val), self.y_val)
            
            self.train_losses.append(loss.item())
            self.val_losses.append(val_loss.item())
            
            if val_loss.item() < best_val_loss:
                best_val_loss = val_loss.item()
                patience_counter = 0
                self.best_state = model.state_dict().copy()
            else:
                patience_counter += 1
            
            if (epoch+1) % 10 == 0:
                print(f"Epoch [{epoch+1}/{num_epochs}], Loss: {loss.item():.6f}, Val Loss: {val_loss.item():.6f}")
            
            if patience_counter >= patience:
                print(f"早停于 epoch {epoch+1}")
                model.load_state_dict(self.best_state)
                break
    
    def evaluate(self, model):
        model.eval()
        with torch.no_grad():
            pred_scaled = model(self.X_test)
        
        pred_raw = self.label_scaler.inverse_transform(pred_scaled.cpu().numpy())
        true_raw = self.y_test_raw
        
        mse = np.mean((pred_raw - true_raw) ** 2)
        rmse = np.sqrt(mse)
        mae = np.mean(np.abs(pred_raw - true_raw))
        
        print(f"\n测试集评估:")
        print(f"  MSE: {mse:.6f}")
        print(f"  RMSE: {rmse:.6f}")
        print(f"  MAE: {mae:.6f}")
        
        for i, col in enumerate(self.label_cols):
            mae_i = np.mean(np.abs(pred_raw[:, i] - true_raw[:, i]))
            print(f"  {col} MAE: {mae_i:.4f}")
    
    def save_model(self, model):
        path = os.path.join(self.root_dir, "train", "models", "lstm.pth")
        torch.save({
            'model_state_dict': model.state_dict(),
            'model_config': {
                'input_size': len(self.features),
                'hidden_size': model.lstm.hidden_size,
                'output_size': len(self.label_cols),
            },
            'feature_scaler': self.feature_scaler,
            'label_scaler': self.label_scaler,
        }, path)
        print(f"\n模型已保存: {path}")
    
    def run(self, hidden_size=128, num_epochs=200, learning_rate=0.001):
        print("="*60)
        print("LSTM 台风预测模型训练")
        print("="*60)
        
        self.load_data()
        
        model = LSTMModel(len(self.features), hidden_size, len(self.label_cols)).to(self.device)
        print(f"参数量: {sum(p.numel() for p in model.parameters()):,}")
        
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
        
        self.train(model, criterion, optimizer, num_epochs)
        self.evaluate(model)
        self.save_model(model)
        
        print("\n训练完成！")
        return model


if __name__ == "__main__":
    trainer = Trainer(csv_path="dataset/data/processed/data.csv")
    model = trainer.run()
