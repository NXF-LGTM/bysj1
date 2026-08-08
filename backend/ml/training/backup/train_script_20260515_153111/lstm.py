#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LSTM 台风预测模型 - 使用独立的训练/验证/测试集
支持区分不同台风的预测结果
使用标签标准化，学习所有台风的平均规律
"""

import os
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import json
from sklearn.preprocessing import StandardScaler
from collections import defaultdict
try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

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


class TrainerWithSeparateFiles:
    def __init__(
        self,
        train_path=None,
        val_path=None,
        test_path=None,
        label_columns=None,
        important_features=None,
        sequence_length=5,
    ):
        self.train_path = train_path
        self.val_path = val_path
        self.test_path = test_path
        self.label_cols = label_columns
        self.important_features = important_features
        self.sequence_length = sequence_length
        
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_dir = os.path.dirname(os.path.dirname(self.script_dir))
        
        os.makedirs(os.path.join(self.root_dir, "train", "models"), exist_ok=True)
        os.makedirs(os.path.join(self.root_dir, "runs", "analysis"), exist_ok=True)
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"使用设备: {self.device}")
        
        # 标准化器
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
        
        # 保存原始数据用于评估
        self.y_train_raw = None
        self.y_val_raw = None
        self.y_test_raw = None
        
        # 保存元数据（台风ID、时间戳等）
        self.train_metadata = []
        self.val_metadata = []
        self.test_metadata = []
    
    def _normalize_lon(self, lon):
        """将经度从 0-360 转换为 -180 到 180"""
        if pd.isna(lon):
            return lon
        if lon > 180:
            return lon - 360
        return lon
    
    def _load_csv_with_typhoon_info(self, file_path, dataset_name):
        """加载CSV文件，按台风分组构建序列"""
        print(f"\n加载{dataset_name}: {file_path}")
        
        # 读取数据
        df = pd.read_csv(file_path, encoding='utf-8')
        print(f"  {dataset_name}形状: {df.shape}")
        print(f"  列名: {df.columns.tolist()}")
        
        # 检查SID列
        if 'SID' not in df.columns:
            raise ValueError(f"{dataset_name}中缺少SID列（台风ID）")
        
        # 只保留SID非空的行
        df = df[df['SID'].notna()].copy()
        if len(df) == 0:
            raise ValueError(f"{dataset_name}中没有有效的SID数据")
        
        # 统计台风信息
        typhoon_counts = df['SID'].value_counts()
        print(f"  包含 {len(typhoon_counts)} 个台风:")
        for sid, count in list(typhoon_counts.items())[:5]:  # 只显示前5个
            print(f"    台风 {sid}: {count} 条记录")
        if len(typhoon_counts) > 5:
            print(f"    ... 还有 {len(typhoon_counts)-5} 个台风")
        
        # 经度转换
        if 'LON' in df.columns and df['LON'].max() > 180:
            df['LON'] = df['LON'].apply(self._normalize_lon)
            print(f"  经度已转换")
        
        # 特征列和标签列
        if self.important_features is None:
            self.important_features = ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 
                                       'DIST2LAND', 'STORM_SPEED', 'STORM_DIR']
        
        if self.label_cols is None:
            self.label_cols = ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES']
        
        # 处理缺失值
        all_columns = self.important_features + self.label_cols
        for col in all_columns:
            if col in df.columns:
                df[col] = df[col].ffill()
                df[col] = df[col].bfill()
                df[col] = df[col].fillna(0)
        
        # 按台风分组构建序列
        sequences = []
        targets = []
        metadata = []
        
        for sid in df['SID'].unique():
            typhoon_df = df[df['SID'] == sid].sort_values('ISO_TIME')
            
            if len(typhoon_df) < self.sequence_length + 1:
                continue
            
            # 提取特征和标签
            X = typhoon_df[self.important_features].values.astype(np.float32)
            y = typhoon_df[self.label_cols].values.astype(np.float32)
            timestamps = typhoon_df['ISO_TIME'].values
            names = typhoon_df['NAME'].values if 'NAME' in typhoon_df.columns else [sid] * len(typhoon_df)
            
            # 滑动窗口
            for i in range(len(X) - self.sequence_length):
                sequences.append(X[i:i + self.sequence_length])
                targets.append(y[i + self.sequence_length])
                metadata.append({
                    'typhoon_id': sid,
                    'typhoon_name': names[i + self.sequence_length],
                    'timestamp': timestamps[i + self.sequence_length],
                    'forecast_hour': self.sequence_length * 6,
                })
        
        if len(sequences) == 0:
            raise ValueError(f"{dataset_name}中没有足够的序列数据")
        
        X_seq = np.array(sequences)
        y_seq = np.array(targets)
        
        print(f"  {dataset_name}总序列数: {len(sequences)}")
        print(f"  X形状: {X_seq.shape}, y形状: {y_seq.shape}")
        
        return X_seq, y_seq, metadata
    
    def load_data(self):
        """加载训练、验证、测试集，并进行标准化"""
        print("=" * 60)
        print("加载数据集")
        print("=" * 60)
        
        # 检查文件是否存在
        for path, name in [(self.train_path, "训练集"), 
                          (self.val_path, "验证集"), 
                          (self.test_path, "测试集")]:
            if not os.path.exists(path):
                raise FileNotFoundError(f"{name}文件不存在: {path}")
            print(f"✅ {name}: {path}")
        
        # 加载数据集
        X_train_seq, y_train_seq, self.train_metadata = self._load_csv_with_typhoon_info(
            self.train_path, "训练集"
        )
        X_val_seq, y_val_seq, self.val_metadata = self._load_csv_with_typhoon_info(
            self.val_path, "验证集"
        )
        X_test_seq, y_test_seq, self.test_metadata = self._load_csv_with_typhoon_info(
            self.test_path, "测试集"
        )
        
        # 保存原始标签（用于评估时的反标准化）
        self.y_train_raw = y_train_seq
        self.y_val_raw = y_val_seq
        self.y_test_raw = y_test_seq
        
        # ========== 特征标准化 ==========
        print("\n" + "=" * 60)
        print("特征标准化")
        print("=" * 60)
        
        # 使用训练集拟合特征标准化器
        train_features_flat = X_train_seq.reshape(-1, len(self.important_features))
        self.feature_scaler.fit(train_features_flat)
        print(f"特征标准化器拟合完成（使用训练集）")
        print(f"  特征均值范围: [{self.feature_scaler.mean_.min():.2f}, {self.feature_scaler.mean_.max():.2f}]")
        print(f"  特征标准差范围: [{self.feature_scaler.scale_.min():.2f}, {self.feature_scaler.scale_.max():.2f}]")
        
        # ========== 标签标准化（重要！） ==========
        print("\n" + "=" * 60)
        print("标签标准化")
        print("=" * 60)
        
        # 使用训练集拟合标签标准化器
        train_labels_flat = y_train_seq.reshape(-1, len(self.label_cols))
        self.label_scaler.fit(train_labels_flat)
        print(f"标签标准化器拟合完成（使用训练集）")
        print(f"  标签均值:")
        for i, col in enumerate(self.label_cols):
            print(f"    {col}: {self.label_scaler.mean_[i]:.4f}")
        print(f"  标签标准差:")
        for i, col in enumerate(self.label_cols):
            print(f"    {col}: {self.label_scaler.scale_[i]:.4f}")
        
        # 标准化所有数据集
        def normalize_features(sequences):
            original_shape = sequences.shape
            flat = sequences.reshape(-1, len(self.important_features))
            flat_scaled = self.feature_scaler.transform(flat)
            return flat_scaled.reshape(original_shape)
        
        def normalize_labels(labels):
            original_shape = labels.shape
            flat = labels.reshape(-1, len(self.label_cols))
            flat_scaled = self.label_scaler.transform(flat)
            return flat_scaled.reshape(original_shape)
        
        X_train_norm = normalize_features(X_train_seq)
        X_val_norm = normalize_features(X_val_seq)
        X_test_norm = normalize_features(X_test_seq)
        
        y_train_norm = normalize_labels(y_train_seq)
        y_val_norm = normalize_labels(y_val_seq)
        y_test_norm = normalize_labels(y_test_seq)
        
        # 转换为PyTorch张量
        self.X_train = torch.FloatTensor(X_train_norm).to(self.device)
        self.X_val = torch.FloatTensor(X_val_norm).to(self.device)
        self.X_test = torch.FloatTensor(X_test_norm).to(self.device)
        self.y_train = torch.FloatTensor(y_train_norm).to(self.device)
        self.y_val = torch.FloatTensor(y_val_norm).to(self.device)
        self.y_test = torch.FloatTensor(y_test_norm).to(self.device)
        
        print(f"\n最终数据集大小:")
        print(f"  训练集: {len(self.X_train)} 个样本")
        print(f"  验证集: {len(self.X_val)} 个样本")
        print(f"  测试集: {len(self.X_test)} 个样本")
        
        # 打印标准化后的统计信息
        print(f"\n标准化后标签统计:")
        print(f"  训练集标签均值: {self.y_train.mean().item():.4f}")
        print(f"  训练集标签标准差: {self.y_train.std().item():.4f}")
    
    def train(self, model, criterion, optimizer, num_epochs):
        """训练模型（使用标准化后的标签）"""
        print("\n开始训练...")
        model.train()
        
        best_val_loss = float('inf')
        patience_counter = 0
        patience = 20
        
        for epoch in range(num_epochs):
            model.train()
            optimizer.zero_grad()
            outputs = model(self.X_train)
            train_loss = criterion(outputs, self.y_train)
            
            if torch.isnan(train_loss) or torch.isinf(train_loss):
                print(f"❌ Epoch {epoch+1}: 训练损失为 {train_loss.item()}，停止训练")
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
                print(f"Epoch [{epoch + 1}/{num_epochs}], "
                      f"Train Loss: {train_loss.item():.6f}, "
                      f"Val Loss: {val_loss.item():.6f}")
            
            if patience_counter >= patience:
                print(f"\n早停: 验证损失 {patience} 轮未改善，停止训练")
                model.load_state_dict(self.best_model_state)
                break
    
    def evaluate(self, model):
        """在测试集上评估模型（反标准化后计算原始尺度误差）"""
        model.eval()
        with torch.no_grad():
            y_pred_norm = model(self.X_test)
        
        # 反标准化预测值
        y_pred_norm_np = y_pred_norm.cpu().numpy()
        y_pred_raw = self.label_scaler.inverse_transform(y_pred_norm_np)
        y_true_raw = self.y_test_raw
        
        # 计算原始尺度的误差
        mse = np.mean((y_pred_raw - y_true_raw) ** 2)
        rmse = np.sqrt(mse)
        mae = np.mean(np.abs(y_pred_raw - y_true_raw))
        
        print(f"\n{'='*60}")
        print(f"测试集评估指标（原始尺度）")
        print(f"{'='*60}")
        print(f"均方误差 (MSE): {mse:.6f}")
        print(f"均方根误差 (RMSE): {rmse:.6f}")
        print(f"平均绝对误差 (MAE): {mae:.6f}")
        
        print(f"\n各输出维度详细评估（原始尺度）:")
        print(f"{'-'*60}")
        for i, col in enumerate(self.label_cols):
            mae_i = np.mean(np.abs(y_pred_raw[:, i] - y_true_raw[:, i]))
            rmse_i = np.sqrt(np.mean((y_pred_raw[:, i] - y_true_raw[:, i]) ** 2))
            print(f"  {col:12s} | MAE: {mae_i:8.4f} | RMSE: {rmse_i:8.4f}")
        
        # 计算R²分数
        ss_res = np.sum((y_true_raw - y_pred_raw) ** 2, axis=0)
        ss_tot = np.sum((y_true_raw - np.mean(y_true_raw, axis=0)) ** 2, axis=0)
        r2_scores = 1 - (ss_res / (ss_tot + 1e-8))
        
        print(f"\nR² 决定系数:")
        for i, col in enumerate(self.label_cols):
            print(f"  {col:12s}: {r2_scores[i]:.4f}")
        print(f"{'='*60}")
        
        return y_pred_raw
    
    def save_predictions(self, model):
        """保存预测结果（反标准化后的原始值）"""
        model.eval()
        with torch.no_grad():
            y_pred_norm = model(self.X_test)
        
        y_pred_norm_np = y_pred_norm.cpu().numpy()
        y_pred_raw = self.label_scaler.inverse_transform(y_pred_norm_np)
        y_true_raw = self.y_test_raw
        
        # 创建结果DataFrame
        results = []
        for i in range(len(y_pred_raw)):
            row = {}
            
            # 添加台风信息
            if i < len(self.test_metadata):
                row['typhoon_id'] = self.test_metadata[i]['typhoon_id']
                row['typhoon_name'] = self.test_metadata[i]['typhoon_name']
                row['timestamp'] = self.test_metadata[i]['timestamp']
                row['forecast_hour'] = self.test_metadata[i]['forecast_hour']
            
            # 添加预测值和真实值（原始尺度）
            for j, col in enumerate(self.label_cols):
                row[f'pred_{col}'] = y_pred_raw[i, j]
                row[f'true_{col}'] = y_true_raw[i, j]
                row[f'error_{col}'] = y_pred_raw[i, j] - y_true_raw[i, j]
                row[f'abs_error_{col}'] = abs(y_pred_raw[i, j] - y_true_raw[i, j])
            
            results.append(row)
        
        df_results = pd.DataFrame(results)
        
        # 保存所有结果
        save_path = os.path.join(self.root_dir, "runs", "analysis", "predictions.csv")
        df_results.to_csv(save_path, index=False, encoding='utf-8-sig')
        print(f"\n✅ 预测结果已保存至: {save_path}")
        print(f"   共 {len(df_results)} 条预测记录")
        
        if 'typhoon_id' in df_results.columns:
            print(f"   涉及 {df_results['typhoon_id'].nunique()} 个台风")
        
        # 按台风分别保存
        if 'typhoon_id' in df_results.columns:
            typhoon_dir = os.path.join(self.root_dir, "runs", "analysis", "by_typhoon")
            os.makedirs(typhoon_dir, exist_ok=True)
            
            for tid in df_results['typhoon_id'].unique():
                typhoon_df = df_results[df_results['typhoon_id'] == tid]
                typhoon_path = os.path.join(typhoon_dir, f"{tid}_predictions.csv")
                typhoon_df.to_csv(typhoon_path, index=False, encoding='utf-8-sig')
            print(f"✅ 各台风结果已保存至: {typhoon_dir}")
        
        # 生成统计报告
        self._generate_report(df_results)
        
        return df_results
    
    def _generate_report(self, df_results):
        """生成统计报告"""
        report_path = os.path.join(self.root_dir, "runs", "analysis", "prediction_report.txt")
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("="*80 + "\n")
            f.write("台风路径预测结果报告\n")
            f.write("="*80 + "\n\n")
            
            f.write(f"配置信息:\n")
            f.write(f"  序列长度: {self.sequence_length} 个时间步 ({self.sequence_length * 6}小时)\n")
            f.write(f"  特征数量: {len(self.important_features)}\n\n")
            
            f.write(f"总体统计:\n")
            f.write(f"  总预测样本数: {len(df_results)}\n")
            if 'typhoon_id' in df_results.columns:
                f.write(f"  涉及台风数量: {df_results['typhoon_id'].nunique()}\n\n")
                
                f.write("各台风详细统计:\n")
                f.write("-"*80 + "\n")
                
                for tid in df_results['typhoon_id'].unique():
                    typhoon_df = df_results[df_results['typhoon_id'] == tid]
                    f.write(f"\n台风 {tid}:\n")
                    f.write(f"  样本数量: {len(typhoon_df)}\n")
                    if 'timestamp' in typhoon_df.columns and len(typhoon_df) > 0:
                        f.write(f"  时间范围: {typhoon_df['timestamp'].min()} 至 {typhoon_df['timestamp'].max()}\n")
                    f.write(f"\n  平均绝对误差:\n")
                    for col in self.label_cols:
                        error_col = f'abs_error_{col}'
                        if error_col in typhoon_df.columns:
                            f.write(f"    {col}: {typhoon_df[error_col].mean():.4f}\n")
            
            f.write("\n" + "="*80 + "\n")
        
        print(f"✅ 统计报告已保存至: {report_path}")
    
    def _plot_losses(self):
        """绘制损失曲线"""
        if plt is None:
            print("警告: matplotlib未安装，跳过损失曲线绘制")
            return
        
        plt.figure(figsize=(12, 5))
        
        # 损失曲线
        plt.subplot(1, 2, 1)
        plt.plot(self.train_losses, label='训练损失', color='blue', linewidth=2)
        plt.plot(self.val_losses, label='验证损失', color='red', linewidth=2)
        plt.title('训练与验证损失曲线', fontsize=14)
        plt.xlabel('训练轮次', fontsize=12)
        plt.ylabel('损失值 (MSE - 标准化)', fontsize=12)
        plt.legend(fontsize=12)
        plt.grid(True, alpha=0.3)
        
        # 损失差异
        plt.subplot(1, 2, 2)
        if len(self.train_losses) == len(self.val_losses):
            diff = np.array(self.val_losses) - np.array(self.train_losses)
            plt.plot(diff, label='验证-训练损失差', color='green', linewidth=2)
            plt.title('过拟合检测', fontsize=14)
            plt.xlabel('训练轮次', fontsize=12)
            plt.ylabel('损失差值', fontsize=12)
            plt.legend(fontsize=12)
            plt.grid(True, alpha=0.3)
            plt.axhline(y=0, color='black', linestyle='--', alpha=0.5)
        
        plt.tight_layout()
        loss_curve_path = os.path.join(self.root_dir, "runs", "analysis", "lstm_loss_curve.png")
        plt.savefig(loss_curve_path, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"损失曲线已保存至: {loss_curve_path}")
    
    def save_model(self, model):
        """保存模型和标准化器"""
        save_path = os.path.join(self.root_dir, "train", "models", "lstm.pth")
        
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
        }, save_path)
        print(f"模型已保存至: {save_path}")
        
        # 保存配置JSON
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
        print(f"模型配置已保存至: {config_path}")
    
    def run(self, hidden_size=128, num_epochs=200, learning_rate=0.001):
        """运行完整训练流程"""
        print("=" * 60)
        print("LSTM 台风预测模型训练")
        print("=" * 60)
        
        print("\n[步骤1] 加载数据...")
        self.load_data()
        
        print("\n[步骤2] 创建模型...")
        input_size = len(self.important_features)
        model = LSTMModel(input_size, hidden_size, len(self.label_cols)).to(self.device)
        print(f"  输入维度: {input_size}")
        print(f"  隐藏单元: {hidden_size}")
        print(f"  输出维度: {len(self.label_cols)}")
        
        # 计算模型参数量
        total_params = sum(p.numel() for p in model.parameters())
        print(f"  总参数量: {total_params:,}")
        
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
        
        print("\n[步骤3] 训练模型...")
        self.train(model, criterion, optimizer, num_epochs)
        
        print("\n[步骤4] 评估模型...")
        self.evaluate(model)
        
        print("\n[步骤5] 绘制损失曲线...")
        self._plot_losses()
        
        print("\n[步骤6] 保存预测结果...")
        self.save_predictions(model)
        
        print("\n[步骤7] 保存模型...")
        self.save_model(model)
        
        print("\n" + "=" * 60)
        print("✅ 训练完成！")
        print("=" * 60)
        
        return model


def predict_next_step(model, feature_scaler, label_scaler, input_sequence, important_features, label_cols, device='cpu'):
    """
    预测下一个时间步（使用训练好的模型）
    
    Args:
        model: 训练好的LSTM模型
        feature_scaler: 特征标准化器
        label_scaler: 标签标准化器
        input_sequence: 输入序列，shape=(sequence_length, n_features)
        important_features: 特征列名列表
        label_cols: 标签列名列表
        device: 设备
    
    Returns:
        预测结果字典（原始尺度）
    """
    model.eval()
    model.to(device)
    
    # 标准化输入
    input_scaled = feature_scaler.transform(input_sequence)
    input_tensor = torch.FloatTensor(input_scaled).unsqueeze(0).to(device)
    
    with torch.no_grad():
        prediction_scaled = model(input_tensor)
    
    # 反标准化预测值
    prediction_scaled_np = prediction_scaled.cpu().numpy()
    prediction_raw = label_scaler.inverse_transform(prediction_scaled_np)[0]
    
    result = {}
    for i, col in enumerate(label_cols):
        result[col] = prediction_raw[i]
    
    return result


if __name__ == "__main__":
    base_dir = r"c:\Users\Administrator\Desktop\BYSJ"
    
    trainer = TrainerWithSeparateFiles(
        train_path=os.path.join(base_dir, "algorithm", "dataset", "data", "processed", "train.csv"),
        val_path=os.path.join(base_dir, "algorithm", "dataset", "data", "processed", "val.csv"),
        test_path=os.path.join(base_dir, "algorithm", "dataset", "data", "processed", "test.csv"),
        label_columns=['LAT', 'LON', 'WMO_WIND', 'WMO_PRES'],
        sequence_length=5,
        important_features=['LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR'],
    )
    
    model = trainer.run(
        hidden_size=128,
        num_epochs=200,
        learning_rate=0.001,  # 稍微提高学习率，因为现在损失变小了
    )