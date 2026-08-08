#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LSTM训练脚本生成器
功能：根据JSON配置生成LSTM训练脚本
"""

import os
import json
import logging
from datetime import datetime

# 设置日志
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class LSTMScriptGenerator:
    """LSTM训练脚本生成器"""

    def __init__(self, config_path=None):
        """
        初始化生成器

        Args:
            config_path: JSON配置文件路径
        """
        # 获取项目根目录（文件位于 backend/ml/training/script/train_script_generator.py）
        script_dir = os.path.dirname(os.path.abspath(__file__))   # backend/ml/training/script
        TRAINING_ROOT = os.path.dirname(script_dir)                # backend/ml/training
        BACKEND_ROOT = os.path.dirname(os.path.dirname(TRAINING_ROOT))  # backend/
        self.root_dir = TRAINING_ROOT                              # 向后兼容

        # 配置路径
        self.config_path = config_path or os.path.join(
            self.root_dir, "config", "algorithm.json"
        )

        # 输出目录
        self.output_dir = os.path.join(self.root_dir, "train", "script")

        # 常用路径（供生成脚本引用）
        self._backend_root = BACKEND_ROOT
        self._training_root = TRAINING_ROOT

        # 确保输出目录存在
        os.makedirs(self.output_dir, exist_ok=True)

        # 加载配置
        self.config = self._load_config()
        self.lstm_config = self._extract_lstm_config()

    def _load_config(self):
        """加载JSON配置"""
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"配置文件加载失败: {e}")
            return {}

    def _extract_value(self, config, key, default=None):
        """提取配置值（处理嵌套的value结构）"""
        value = config.get(key, default)
        if isinstance(value, dict) and "value" in value:
            return value["value"]
        return value

    def _extract_lstm_config(self):
        """提取LSTM配置"""
        train_config = self.config.get("train", {})
        algorithm_config = train_config.get("algorithm", {})
        algorithm_options = algorithm_config.get("options", {})

        lstm_config = algorithm_options.get("lstm", {})
        
        # 提取各部分配置
        trainer_config = lstm_config.get("trainer", {})
        run_config = lstm_config.get("run", {})
        
        # 处理配置值
        def process_config(config):
            processed = {}
            for key, value in config.items():
                processed[key] = self._extract_value({key: value}, key, value)
            return processed
        
        return {
            "trainer": process_config(trainer_config),
            "run": process_config(run_config),
        }

    def generate_lstm_script(self):
        """生成LSTM训练脚本"""
        logger.info("开始生成LSTM训练脚本")
        
        if not self.lstm_config:
            logger.error("无法提取LSTM配置")
            return False
        
        # 生成脚本内容
        script_content = self._generate_script_content()
        
        # 保存到输出目录
        output_file = os.path.join(self.output_dir, "lstm.py")
        
        try:
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(script_content)
            
            logger.info(f"LSTM训练脚本生成成功: {output_file}")
            return True
        
        except Exception as e:
            logger.error(f"脚本生成失败: {e}")
            return False

    def _generate_script_content(self):
        """生成脚本内容"""
        
        trainer = self.lstm_config.get("trainer", {})
        run_config = self.lstm_config.get("run", {})
        
        # 获取配置值
        default_csv = os.path.join(self._backend_root, "storage", "datasets", "raw", "processed", "train.csv")
        csv_path = trainer.get("csv_path", default_csv)
        label_columns = trainer.get("label_columns", ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES'])
        sequence_length = trainer.get("sequence_length", 5)
        important_features = trainer.get("important_features", [
            'LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR'
        ])
        
        hidden_size = run_config.get("hidden_size", 128)
        num_epochs = run_config.get("num_epochs", 200)
        learning_rate = run_config.get("learning_rate", 0.001)
        
        # 生成脚本
        script = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LSTM 台风预测模型 - 独立训练脚本
自动生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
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

# 路径推导（生成的脚本位于 backend/ml/training/train/script/lstm.py）
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))          # backend/ml/training/train/script
TRAINING_ROOT = os.path.dirname(os.path.dirname(_SCRIPT_DIR))     # backend/ml/training
BACKEND_ROOT = os.path.dirname(os.path.dirname(TRAINING_ROOT))    # backend/

# 数据配置
CSV_PATH = r"{csv_path}"
LABEL_COLUMNS = {label_columns}
SEQUENCE_LENGTH = {sequence_length}
IMPORTANT_FEATURES = {important_features}

# 模型配置
HIDDEN_SIZE = {hidden_size}
NUM_EPOCHS = {num_epochs}
LEARNING_RATE = {learning_rate}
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
        print(f"使用设备: {{self.device}}")
        
        self.scaler = StandardScaler()
        self.losses = []
        
        self.X_train = None
        self.X_val = None
        self.X_test = None
        self.y_train = None
        self.y_val = None
        self.y_test = None
    
    def load_data(self):
        """加载数据"""
        print(f"加载数据: {{CSV_PATH}}")
        
        if not os.path.exists(CSV_PATH):
            raise FileNotFoundError(f"数据文件不存在: {{CSV_PATH}}")
        
        self.data = pd.read_csv(CSV_PATH)
        print(f"数据形状: {{self.data.shape}}")
        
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
        
        # 提取特征和标签
        X = self.data[IMPORTANT_FEATURES].astype(float)
        y = self.data[LABEL_COLUMNS].astype(float)
        
        # 标准化特征
        X_scaled = self.scaler.fit_transform(X)
        
        # 构建序列
        sequences = []
        targets = []
        for i in range(len(X_scaled) - SEQUENCE_LENGTH):
            sequences.append(X_scaled[i:i + SEQUENCE_LENGTH])
            targets.append(y.iloc[i + SEQUENCE_LENGTH].values)
        
        X_seq = np.array(sequences)
        y_seq = np.array(targets)
        print(f"序列形状: X={{X_seq.shape}}, y={{y_seq.shape}}")
        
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
        
        print(f"训练集: {{self.X_train.shape}}")
        print(f"验证集: {{self.X_val.shape}}")
        print(f"测试集: {{self.X_test.shape}}")
    
    def train(self, model):
        """训练模型"""
        print("\\n开始训练...")
        
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)
        
        model.train()
        
        for epoch in range(NUM_EPOCHS):
            optimizer.zero_grad()
            outputs = model(self.X_train)
            loss = criterion(outputs, self.y_train)
            
            if torch.isnan(loss) or torch.isinf(loss):
                print(f"Epoch {{epoch+1}}: 损失值为 {{loss.item()}}，停止训练")
                break
            
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            
            self.losses.append(loss.item())
            
            if (epoch + 1) % 10 == 0:
                print(f"Epoch [{{epoch + 1}}/{{NUM_EPOCHS}}], Loss: {{loss.item():.6f}}")
    
    def evaluate(self, model):
        """评估模型"""
        model.eval()
        with torch.no_grad():
            y_pred = model(self.X_test)
            
            mse = nn.MSELoss()(y_pred, self.y_test)
            rmse = torch.sqrt(mse)
            mae = torch.mean(torch.abs(y_pred - self.y_test))
            
            print(f"\\n模型评估指标:")
            print(f"  均方误差 (MSE): {{mse.item():.6f}}")
            print(f"  均方根误差 (RMSE): {{rmse.item():.6f}}")
            print(f"  平均绝对误差 (MAE): {{mae.item():.6f}}")
            
            print(f"\\n各输出维度 MAE:")
            for i, col in enumerate(LABEL_COLUMNS):
                mae_i = torch.mean(torch.abs(y_pred[:, i] - self.y_test[:, i]))
                print(f"  {{col}}: {{mae_i.item():.6f}}")
    
    def save_model(self, model):
        """保存模型"""
        model_dir = MODEL_OUTPUT_DIR
        os.makedirs(model_dir, exist_ok=True)

        model_path = os.path.join(model_dir, "lstm.pth")
        torch.save({{
            'model_state_dict': model.state_dict(),
            'model_config': {{
                'input_size': len(IMPORTANT_FEATURES),
                'hidden_size': HIDDEN_SIZE,
                'output_size': len(LABEL_COLUMNS),
            }},
            'scaler': self.scaler,
            'important_features': IMPORTANT_FEATURES,
            'label_cols': LABEL_COLUMNS,
            'sequence_length': SEQUENCE_LENGTH,
        }}, model_path)
        print(f"模型已保存: {{model_path}}")
    
    def plot_loss(self):
        """绘制损失曲线"""
        plt.figure(figsize=(10, 6))
        plt.plot(self.losses, label="训练损失", color='blue')
        plt.title("LSTM训练损失曲线")
        plt.xlabel("训练轮次")
        plt.ylabel("损失值")
        plt.legend()
        plt.grid(True)
        plt.yscale('log')
        
        runs_dir = RUNS_OUTPUT_DIR
        os.makedirs(runs_dir, exist_ok=True)

        save_path = os.path.join(runs_dir, "lstm_loss_curve.png")
        plt.savefig(save_path, dpi=150)
        plt.close()
        print(f"损失曲线已保存: {{save_path}}")
    
    def run(self):
        """运行训练"""
        print("=" * 60)
        print("LSTM 台风预测模型训练")
        print("=" * 60)
        
        self.load_data()
        
        input_size = len(IMPORTANT_FEATURES)
        model = LSTMModel(input_size).to(self.device)
        print(f"模型参数量: {{sum(p.numel() for p in model.parameters()):,}}")
        
        self.train(model)
        self.evaluate(model)
        self.plot_loss()
        self.save_model(model)
        
        print("\\n训练完成！")
        return model


if __name__ == "__main__":
    trainer = Trainer()
    model = trainer.run()
'''
        
        return script

    def show_status(self):
        """显示生成器状态"""
        print("=" * 60)
        print("LSTM训练脚本生成器状态")
        print("=" * 60)
        
        # 显示配置文件状态
        config_exists = os.path.exists(self.config_path)
        print(f"配置文件: {self.config_path}")
        print(f"   状态: {'存在' if config_exists else '不存在'}")
        
        if config_exists and self.lstm_config:
            trainer = self.lstm_config.get("trainer", {})
            run_config = self.lstm_config.get("run", {})
            print(f"   CSV路径: {trainer.get('csv_path', '未配置')}")
            print(f"   序列长度: {trainer.get('sequence_length', 5)}")
            print(f"   隐藏单元: {run_config.get('hidden_size', 128)}")
            print(f"   训练轮数: {run_config.get('num_epochs', 200)}")
        
        # 显示输出脚本状态
        output_file = os.path.join(self.output_dir, "lstm.py")
        print(f"\n输出脚本: {output_file}")
        print(f"   状态: {'存在' if os.path.exists(output_file) else '不存在'}")
        
        print("=" * 60)


def init(**kwargs):
    """初始化"""
    print("[LSTM脚本生成器] 初始化完成")
    return True


def load_json(config_path=None):
    """加载配置"""
    print("[LSTM脚本生成器] 配置加载完成")
    return True


def run():
    """运行生成任务"""
    try:
        print("[LSTM脚本生成器] 开始生成LSTM训练脚本...")
        
        generator = LSTMScriptGenerator()
        success = generator.generate_lstm_script()
        
        if success:
            print("[LSTM脚本生成器] 训练脚本生成完成")
            return True
        else:
            print("[LSTM脚本生成器] 训练脚本生成失败")
            return False
            
    except Exception as e:
        print(f"[错误] 训练脚本生成失败: {e}")
        return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="LSTM训练脚本生成器")
    parser.add_argument("--config", "-c", help="指定JSON配置文件路径")
    parser.add_argument("--status", action="store_true", help="显示生成器状态")
    
    args = parser.parse_args()
    
    if args.status:
        generator = LSTMScriptGenerator(args.config)
        generator.show_status()
    else:
        print("=" * 60)
        print("LSTM训练脚本生成器")
        print("=" * 60)
        
        if not init():
            print("❌ 初始化失败")
            exit(1)
        
        if not load_json(args.config):
            print("❌ 配置加载失败")
            exit(1)
        
        result = run()
        
        if result:
            print("\n✅ LSTM训练脚本生成完成!")
            print("运行命令: python algorithm/train/script/lstm.py")
        else:
            print("\n❌ 训练脚本生成失败")
            exit(1)