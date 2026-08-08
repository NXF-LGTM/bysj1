#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LSTM 台风预测模型 - 按台风分组训练
回归任务：预测 LAT, LON, WMO_WIND, WMO_PRES
"""

import os
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from collections import defaultdict
try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

# ============================================================
# 🔧 自动生成的配置 - 请勿手动修改
# ============================================================

# 📊 训练器配置
CSV_PATH = "dataset/data/processed/data.csv"
LABEL_COLUMNS = ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES']
IMPORTANT_FEATURES = ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR']
TEST_SIZE = 0.2
VAL_SIZE = 0.1
RANDOM_STATE = 42
SEQUENCE_LENGTH = 5

# 🚀 运行配置
HIDDEN_SIZE = 128
NUM_EPOCHS = 200
LEARNING_RATE = 0.001

# ============================================================

if plt is not None:
    plt.rcParams["font.sans-serif"] = ["SimHei"]
    plt.rcParams["axes.unicode_minus"] = False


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
    def __init__(
        self,
        csv_path=None,
        label_columns=None,
        important_features=None,
        test_size=0.2,
        val_size=0.1,
        random_state=42,
        sequence_length=5,
    ):
        self.csv_path = csv_path
        self.label_cols = label_columns or LABEL_COLUMNS
        self.important_features = important_features or IMPORTANT_FEATURES
        self.test_size = test_size
        self.val_size = val_size
        self.random_state = random_state
        self.sequence_length = sequence_length
        
        # 获取项目根目录
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_dir = os.path.dirname(os.path.dirname(self.script_dir))
        
        # 确保目录存在
        os.makedirs(os.path.join(self.root_dir, "train", "models"), exist_ok=True)
        os.makedirs(os.path.join(self.root_dir, "runs", "analysis"), exist_ok=True)
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"使用设备: {self.device}")
        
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
        self.y_train_raw = None
        self.y_val_raw = None
        self.y_test_raw = None
        self.test_typhoon_ids = []
    
    def _normalize_lon(self, lon):
        if lon > 180:
            return lon - 360
        return lon
    
    def load_data(self):
        """加载和预处理数据 - 按台风分组"""
        if not self.csv_path:
            raise ValueError("必须提供CSV文件路径")
        
        if not os.path.exists(self.csv_path):
            absolute_path = os.path.join(self.root_dir, self.csv_path)
            if os.path.exists(absolute_path):
                self.csv_path = absolute_path
            else:
                raise FileNotFoundError(f"找不到文件: {self.csv_path}")
        
        print(f"\n加载数据: {self.csv_path}")
        self.data = pd.read_csv(self.csv_path)
        print(f"数据形状: {self.data.shape}")
        print(f"列名: {self.data.columns.tolist()}")
        
        # 经度转换
        if 'LON' in self.data.columns:
            self.data['LON'] = self.data['LON'].apply(self._normalize_lon)
            print("经度已转换")
        
        # 检查必要的列
        all_columns = self.important_features + self.label_cols
        for col in all_columns:
            if col not in self.data.columns:
                raise ValueError(f"列 '{col}' 不存在")
        
        # 处理缺失值
        print("\n处理缺失值...")
        for col in all_columns:
            missing = self.data[col].isna().sum()
            if missing > 0:
                self.data[col] = self.data[col].ffill()
                self.data[col] = self.data[col].bfill()
                self.data[col] = self.data[col].fillna(0)
                print(f"  {col}: 填充 {missing} 个缺失值")
        
        # ========== 按台风分组构建序列 ==========
        print("\n按台风分组构建序列...")
        
        all_sequences = []
        all_targets = []
        all_typhoon_ids = []
        
        for sid in self.data['SID'].unique():
            typhoon_df = self.data[self.data['SID'] == sid].sort_values('ISO_TIME')
            
            if len(typhoon_df) < self.sequence_length + 1:
                continue
            
            X = typhoon_df[self.important_features].values.astype(np.float32)
            y = typhoon_df[self.label_cols].values.astype(np.float32)
            
            n_samples = len(X) - self.sequence_length
            for i in range(n_samples):
                all_sequences.append(X[i:i + self.sequence_length])
                all_targets.append(y[i + self.sequence_length])
                all_typhoon_ids.append(sid)
        
        if len(all_sequences) == 0:
            raise ValueError("没有足够长的台风序列")
        
        X_seq = np.array(all_sequences)
        y_seq = np.array(all_targets)
        print(f"\n总序列数: {len(X_seq)}")
        print(f"涉及台风: {len(set(all_typhoon_ids))} 个")
        
        # 标准化特征（使用所有数据整体fit）
        X_flat = X_seq.reshape(-1, len(self.important_features))
        X_scaled = self.feature_scaler.fit_transform(X_flat).reshape(X_seq.shape)
        print(f"特征标准化完成")
        
        # 标准化标签
        y_scaled = self.label_scaler.fit_transform(y_seq)
        print(f"标签标准化完成")
        print(f"  标签均值: {self.label_scaler.mean_}")
        print(f"  标签标准差: {self.label_scaler.scale_}")
        
        # ========== 按台风划分数据集 ==========
        print("\n按台风划分数据集...")
        
        unique_typhoons = list(set(all_typhoon_ids))
        
        # 划分台风
        train_ty, temp_ty = train_test_split(
            unique_typhoons, 
            test_size=self.test_size + self.val_size, 
            random_state=self.random_state
        )
        val_ty, test_ty = train_test_split(
            temp_ty, 
            test_size=self.test_size/(self.test_size+self.val_size), 
            random_state=self.random_state
        )
        
        print(f"训练集台风: {len(train_ty)} 个")
        print(f"验证集台风: {len(val_ty)} 个")
        print(f"测试集台风: {len(test_ty)} 个")
        
        # 根据台风ID划分样本
        train_idx = [i for i, tid in enumerate(all_typhoon_ids) if tid in train_ty]
        val_idx = [i for i, tid in enumerate(all_typhoon_ids) if tid in val_ty]
        test_idx = [i for i, tid in enumerate(all_typhoon_ids) if tid in test_ty]
        
        X_train = X_scaled[train_idx]
        X_val = X_scaled[val_idx]
        X_test = X_scaled[test_idx]
        y_train = y_scaled[train_idx]
        y_val = y_scaled[val_idx]
        y_test = y_scaled[test_idx]
        
        # 转换为PyTorch张量
        self.X_train = torch.FloatTensor(X_train).to(self.device)
        self.X_val = torch.FloatTensor(X_val).to(self.device)
        self.X_test = torch.FloatTensor(X_test).to(self.device)
        self.y_train = torch.FloatTensor(y_train).to(self.device)
        self.y_val = torch.FloatTensor(y_val).to(self.device)
        self.y_test = torch.FloatTensor(y_test).to(self.device)
        
        # 保存原始标签和测试集台风ID
        self.y_test_raw = self.label_scaler.inverse_transform(y_test)
        self.test_typhoon_ids = [all_typhoon_ids[i] for i in test_idx]
        
        print(f"\n训练集: {self.X_train.shape}")
        print(f"验证集: {self.X_val.shape}")
        print(f"测试集: {self.X_test.shape}")
        print(f"序列长度: {self.sequence_length} (对应 {self.sequence_length * 6} 小时)")
    
    def train(self, model, criterion, optimizer, num_epochs):
        print("\n开始训练...")
        
        best_val_loss = float('inf')
        patience_counter = 0
        patience = 20
        
        for epoch in range(num_epochs):
            model.train()
            optimizer.zero_grad()
            outputs = model(self.X_train)
            train_loss = criterion(outputs, self.y_train)
            
            if torch.isnan(train_loss) or torch.isinf(train_loss):
                print(f"Epoch {epoch+1}: 训练损失为 {train_loss.item()}，停止训练")
                break
            
            train_loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            
            model.eval()
            with torch.no_grad():
                val_outputs = model(self.X_val)
                val_loss = criterion(val_outputs, self.y_val)
            
            self.train_losses.append(train_loss.item())
            self.val_losses.append(val_loss.item())
            
            if val_loss.item() < best_val_loss:
                best_val_loss = val_loss.item()
                patience_counter = 0
                self.best_model_state = model.state_dict().copy()
            else:
                patience_counter += 1
            
            if (epoch + 1) % 10 == 0:
                print(f"Epoch [{epoch+1}/{num_epochs}], Train Loss: {train_loss.item():.6f}, Val Loss: {val_loss.item():.6f}")
            
            if patience_counter >= patience:
                print(f"\n早停: 验证损失 {patience} 轮未改善，停止训练")
                model.load_state_dict(self.best_model_state)
                break
    
    def evaluate(self, model):
        """评估模型 - 总体 + 按台风"""
        model.eval()
        with torch.no_grad():
            y_pred_scaled = model(self.X_test)
        
        y_pred_raw = self.label_scaler.inverse_transform(y_pred_scaled.cpu().numpy())
        y_true_raw = self.y_test_raw
        
        # 总体指标
        mse = np.mean((y_pred_raw - y_true_raw) ** 2)
        rmse = np.sqrt(mse)
        mae = np.mean(np.abs(y_pred_raw - y_true_raw))
        
        print(f"\n{'='*60}")
        print(f"测试集评估指标（原始尺度）")
        print(f"{'='*60}")
        print(f"均方误差 (MSE): {mse:.6f}")
        print(f"均方根误差 (RMSE): {rmse:.6f}")
        print(f"平均绝对误差 (MAE): {mae:.6f}")
        
        print(f"\n各输出维度详细评估:")
        print(f"{'-'*60}")
        for i, col in enumerate(self.label_cols):
            mae_i = np.mean(np.abs(y_pred_raw[:, i] - y_true_raw[:, i]))
            rmse_i = np.sqrt(np.mean((y_pred_raw[:, i] - y_true_raw[:, i]) ** 2))
            print(f"  {col:12s} | MAE: {mae_i:8.4f} | RMSE: {rmse_i:8.4f}")
        
        # R²分数
        ss_res = np.sum((y_true_raw - y_pred_raw) ** 2, axis=0)
        ss_tot = np.sum((y_true_raw - np.mean(y_true_raw, axis=0)) ** 2, axis=0)
        r2_scores = 1 - (ss_res / (ss_tot + 1e-8))
        
        print(f"\nR² 决定系数:")
        for i, col in enumerate(self.label_cols):
            print(f"  {col:12s}: {r2_scores[i]:.4f}")
        
        # 按台风评估
        print(f"\n{'='*60}")
        print("按台风评估")
        print(f"{'='*60}")
        
        typhoon_results = defaultdict(lambda: {'pred': [], 'true': []})
        for i, tid in enumerate(self.test_typhoon_ids):
            typhoon_results[tid]['pred'].append(y_pred_raw[i])
            typhoon_results[tid]['true'].append(y_true_raw[i])
        
        for tid, results in typhoon_results.items():
            preds = np.array(results['pred'])
            trues = np.array(results['true'])
            mae_tid = np.mean(np.abs(preds - trues))
            print(f"  台风 {tid}: MAE={mae_tid:.4f}, 样本数={len(preds)}")
        
        print(f"{'='*60}")
        
        return y_pred_raw
    
    def _plot_loss(self):
        if plt is None:
            print("警告: matplotlib未安装，跳过损失曲线绘制")
            return
        
        plt.figure(figsize=(12, 5))
        
        plt.subplot(1, 2, 1)
        plt.plot(self.train_losses, label="训练损失", color='blue', linewidth=2)
        plt.plot(self.val_losses, label="验证损失", color='red', linewidth=2)
        plt.title("训练与验证损失曲线", fontsize=14)
        plt.xlabel("训练轮次", fontsize=12)
        plt.ylabel("损失值 (MSE)", fontsize=12)
        plt.legend(fontsize=12)
        plt.grid(True, alpha=0.3)
        
        plt.subplot(1, 2, 2)
        if len(self.train_losses) == len(self.val_losses):
            diff = np.array(self.val_losses) - np.array(self.train_losses)
            plt.plot(diff, label="验证-训练损失差", color='green', linewidth=2)
            plt.title("过拟合检测", fontsize=14)
            plt.xlabel("训练轮次", fontsize=12)
            plt.ylabel("损失差值", fontsize=12)
            plt.legend(fontsize=12)
            plt.grid(True, alpha=0.3)
            plt.axhline(y=0, color='black', linestyle='--', alpha=0.5)
        
        plt.tight_layout()
        loss_curve_path = os.path.join(self.root_dir, "runs", "analysis", "lstm_loss_curve.png")
        plt.savefig(loss_curve_path, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"损失曲线已保存: {loss_curve_path}")
    
    def save_model(self, model):
        model_save_path = os.path.join(self.root_dir, "train", "models", "lstm.pth")
        
        torch.save({
            'model_state_dict': model.state_dict(),
            'model_config': {
                'input_size': len(self.important_features),
                'hidden_size': model.lstm.hidden_size,
                'output_size': len(self.label_cols),
            },
            'feature_scaler': self.feature_scaler,
            'label_scaler': self.label_scaler,
            'important_features': self.important_features,
            'label_cols': self.label_cols,
            'sequence_length': self.sequence_length,
        }, model_save_path)
        print(f"模型已保存: {model_save_path}")
        
        import json
        config_path = os.path.join(self.root_dir, "train", "models", "model_config.json")
        config = {
            'input_size': len(self.important_features),
            'hidden_size': model.lstm.hidden_size,
            'output_size': len(self.label_cols),
            'important_features': self.important_features,
            'label_cols': self.label_cols,
            'sequence_length': self.sequence_length,
            'feature_scaler_mean': self.feature_scaler.mean_.tolist(),
            'feature_scaler_scale': self.feature_scaler.scale_.tolist(),
            'label_scaler_mean': self.label_scaler.mean_.tolist(),
            'label_scaler_scale': self.label_scaler.scale_.tolist(),
        }
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        print(f"模型配置已保存: {config_path}")
    
    def save_predictions(self, model):
        """保存预测结果（包含台风ID）"""
        model.eval()
        with torch.no_grad():
            y_pred_scaled = model(self.X_test)
        
        y_pred_raw = self.label_scaler.inverse_transform(y_pred_scaled.cpu().numpy())
        y_true_raw = self.y_test_raw
        
        results = []
        for i in range(len(y_pred_raw)):
            row = {'typhoon_id': self.test_typhoon_ids[i]}
            for j, col in enumerate(self.label_cols):
                row[f'pred_{col}'] = y_pred_raw[i, j]
                row[f'true_{col}'] = y_true_raw[i, j]
                row[f'error_{col}'] = y_pred_raw[i, j] - y_true_raw[i, j]
                row[f'abs_error_{col}'] = abs(y_pred_raw[i, j] - y_true_raw[i, j])
            results.append(row)
        
        df_results = pd.DataFrame(results)
        save_path = os.path.join(self.root_dir, "runs", "analysis", "predictions.csv")
        df_results.to_csv(save_path, index=False, encoding='utf-8-sig')
        print(f"预测结果已保存: {save_path}")
        
        # 按台风分别保存
        typhoon_dir = os.path.join(self.root_dir, "runs", "analysis", "by_typhoon")
        os.makedirs(typhoon_dir, exist_ok=True)
        for tid in df_results['typhoon_id'].unique():
            typhoon_df = df_results[df_results['typhoon_id'] == tid]
            typhoon_path = os.path.join(typhoon_dir, f"{tid}.csv")
            typhoon_df.to_csv(typhoon_path, index=False)
        print(f"各台风结果已保存: {typhoon_dir}")
    
    def run(self, hidden_size=128, num_epochs=200, learning_rate=0.001):
        print("=" * 60)
        print("LSTM 台风预测模型训练（按台风分组）")
        print("=" * 60)
        
        print("\n[1/6] 加载数据...")
        self.load_data()
        
        print("\n[2/6] 创建模型...")
        input_size = len(self.important_features)
        model = LSTMModel(input_size, hidden_size, len(self.label_cols)).to(self.device)
        print(f"  输入维度: {input_size}")
        print(f"  隐藏单元: {hidden_size}")
        print(f"  输出维度: {len(self.label_cols)}")
        print(f"  参数量: {sum(p.numel() for p in model.parameters()):,}")
        
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
        
        print("\n[3/6] 训练模型...")
        self.train(model, criterion, optimizer, num_epochs)
        
        print("\n[4/6] 评估模型...")
        self.evaluate(model)
        
        print("\n[5/6] 绘制损失曲线...")
        self._plot_loss()
        
        print("\n[6/6] 保存模型和结果...")
        self.save_model(model)
        self.save_predictions(model)
        
        print("\n" + "=" * 60)
        print("✅ 训练完成！")
        print("=" * 60)
        
        return model


if __name__ == "__main__":
    trainer = Trainer(
        csv_path="dataset/data/processed/data.csv",
        label_columns=['LAT', 'LON', 'WMO_WIND', 'WMO_PRES'],
        important_features=['LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR'],
        test_size=0.2,
        val_size=0.1,
        random_state=42,
        sequence_length=5,
    )
    
    model = trainer.run(
        hidden_size=128,
        num_epochs=200,
        learning_rate=0.001,
    )