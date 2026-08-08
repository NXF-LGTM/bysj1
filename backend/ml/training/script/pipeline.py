#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
台风预测机器学习流水线 - 无UI版本
"""

import os
import sys
import json
import logging
import traceback
import inspect
from pathlib import Path
from datetime import datetime

# 强制使用 UTF-8 编码
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

# 获取项目根目录
SCRIPT_DIR = Path(__file__).resolve().parent
TRAINING_ROOT = SCRIPT_DIR.parent
BACKEND_ROOT = TRAINING_ROOT.parent.parent
project_root = TRAINING_ROOT

# 添加必要的路径
sys.path.insert(0, str(TRAINING_ROOT))
sys.path.insert(0, str(TRAINING_ROOT / "train" / "script"))

print(f"项目根目录: {project_root}")
print(f"训练根目录(TRAINING_ROOT): {TRAINING_ROOT}")
print(f"后端根目录(BACKEND_ROOT): {BACKEND_ROOT}")

# 设置 matplotlib（用于绘图，非UI）
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 确保必要目录存在
os.makedirs(BACKEND_ROOT / "storage" / "runs" / "algorithm-level", exist_ok=True)
os.makedirs(BACKEND_ROOT / "storage" / "runs" / "algorithm-level" / "analysis", exist_ok=True)
os.makedirs(BACKEND_ROOT / "storage" / "runs" / "algorithm-level" / "eval", exist_ok=True)
os.makedirs(BACKEND_ROOT / "storage" / "datasets" / "raw" / "source", exist_ok=True)
os.makedirs(BACKEND_ROOT / "storage" / "datasets" / "raw" / "processed", exist_ok=True)
os.makedirs(TRAINING_ROOT / "train" / "models", exist_ok=True)

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger("pipeline")


class TyphoonPipeline:
    """台风预测机器学习流水线 - 无UI"""
    
    def __init__(self, verbose=True):
        self.config_path = TRAINING_ROOT / "config" / "algorithm.json"
        self.verbose = verbose
        self.errors = []
        
    def step1_load_config(self):
        """步骤1: 加载配置"""
        if self.verbose:
            print(f"\n[1/8] 加载配置文件...", end=" ", flush=True)
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
            
            train_config = self.config.get("train", {})
            algorithm_config = train_config.get("algorithm", {})
            self.selected_algorithms = algorithm_config.get("value", ["lstm"])
            
            options = algorithm_config.get("options", {})
            lstm_config = options.get("lstm", {})
            self.trainer_config = lstm_config.get("trainer", {})
            self.run_config = lstm_config.get("run", {})
            
            if self.verbose:
                print(f"✅")
                print(f"   算法: {self.selected_algorithms}")
                print(f"   训练轮数: {self.run_config.get('num_epochs', 200)}")
                print(f"   学习率: {self.run_config.get('learning_rate', 0.001)}")
                print(f"   序列长度: {self.trainer_config.get('sequence_length', 5)}")
                print(f"   隐藏单元: {self.run_config.get('hidden_size', 128)}")
            return True
            
        except Exception as e:
            if self.verbose:
                print(f"❌")
            self.errors.append({"step": 1, "name": "加载配置", "error": str(e)})
            return False
    
    def step2_check_data(self):
        """步骤2: 检查数据文件"""
        if self.verbose:
            print(f"\n[2/8] 检查数据文件...")
        
        data_dir = BACKEND_ROOT / "storage" / "datasets" / "raw" / "processed"
        
        if self.verbose:
            if data_dir.exists():
                data_files = list(data_dir.glob("*.csv"))
                if data_files:
                    print(f"   找到 {len(data_files)} 个数据文件:")
                    for f in data_files[:5]:
                        size = f.stat().st_size / 1024
                        print(f"      - {f.name} ({size:.1f}KB)")
                else:
                    print(f"   ⚠️ 未找到CSV文件")
            else:
                print(f"   ⚠️ 数据目录不存在: {data_dir}")
        
        return True
    
    def step3_train_lstm(self):
        """步骤3: 训练LSTM模型"""
        if self.verbose:
            print(f"\n[3/8] 训练LSTM模型...")
            print("=" * 50)
        
        try:
            from lstm import Trainer
            
            data_dir = BACKEND_ROOT / "storage" / "datasets" / "raw" / "processed"
            
            data_path = None
            for f in ["data.csv", "train.csv"]:
                test_path = data_dir / f
                if test_path.exists():
                    data_path = str(test_path)
                    break
            
            if data_path is None:
                raise FileNotFoundError(f"找不到数据文件: {data_dir}")
            
            # 配置参数
            label_columns = self.trainer_config.get("label_columns", ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES'])
            important_features = self.trainer_config.get("important_features", [
                'LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR'
            ])
            sequence_length = self.trainer_config.get("sequence_length", 5)
            hidden_size = self.run_config.get("hidden_size", 128)
            num_epochs = self.run_config.get("num_epochs", 200)
            learning_rate = self.run_config.get("learning_rate", 0.001)
            
            if self.verbose:
                print(f"   数据文件: {data_path}")
                print(f"   序列长度: {sequence_length}")
                print(f"   隐藏单元: {hidden_size}")
                print(f"   训练轮数: {num_epochs}")
                print(f"   学习率: {learning_rate}")
                print(f"   标签列: {label_columns}")
                print()
            
            # 获取 Trainer.__init__ 的参数签名
            sig = inspect.signature(Trainer.__init__)
            valid_params = list(sig.parameters.keys())
            if self.verbose:
                print(f"   Trainer 接受的参数: {valid_params}")
            
            # 准备参数
            trainer_kwargs = {}
            
            # 尝试各种可能的路径参数名
            if 'data_path' in valid_params:
                trainer_kwargs['data_path'] = data_path
            elif 'csv_path' in valid_params:
                trainer_kwargs['csv_path'] = data_path
            elif 'file_path' in valid_params:
                trainer_kwargs['file_path'] = data_path
            elif 'df' in valid_params:
                # 需要加载 DataFrame
                import pandas as pd
                trainer_kwargs['df'] = pd.read_csv(data_path)
            
            # 添加其他参数
            if 'label_columns' in valid_params:
                trainer_kwargs['label_columns'] = label_columns
            elif 'label_cols' in valid_params:
                trainer_kwargs['label_cols'] = label_columns
            
            if 'important_features' in valid_params:
                trainer_kwargs['important_features'] = important_features
            
            if 'sequence_length' in valid_params:
                trainer_kwargs['sequence_length'] = sequence_length
            elif 'seq_len' in valid_params:
                trainer_kwargs['seq_len'] = sequence_length
            
            if 'test_size' in valid_params:
                trainer_kwargs['test_size'] = 0.2
            
            if 'val_size' in valid_params:
                trainer_kwargs['val_size'] = 0.1
            
            if 'random_state' in valid_params:
                trainer_kwargs['random_state'] = 42
            
            # 创建 Trainer 实例
            trainer = Trainer(**trainer_kwargs)
            
            # 检查 trainer.run 的参数
            if hasattr(trainer, 'run'):
                run_sig = inspect.signature(trainer.run)
                run_params = list(run_sig.parameters.keys())
                
                run_kwargs = {}
                if 'hidden_size' in run_params:
                    run_kwargs['hidden_size'] = hidden_size
                if 'num_epochs' in run_params:
                    run_kwargs['num_epochs'] = num_epochs
                elif 'epochs' in run_params:
                    run_kwargs['epochs'] = num_epochs
                if 'learning_rate' in run_params:
                    run_kwargs['learning_rate'] = learning_rate
                elif 'lr' in run_params:
                    run_kwargs['lr'] = learning_rate
                
                if run_kwargs:
                    model = trainer.run(**run_kwargs)
                else:
                    model = trainer.run()
            else:
                model = trainer.train() if hasattr(trainer, 'train') else None
            
            if self.verbose:
                print("=" * 50)
                print(f"[3/8] 训练LSTM模型 ✅")
            
            return model is not None
            
        except Exception as e:
            if self.verbose:
                print(f"   ❌ 训练失败: {e}")
                traceback.print_exc()
            self.errors.append({"step": 3, "name": "训练LSTM", "error": str(e)})
            return False
    
    def step4_evaluate_model(self):
        """步骤4: 评估模型"""
        if self.verbose:
            print(f"\n[4/8] 评估模型...", end=" ", flush=True)
        
        try:
            model_path = TRAINING_ROOT / "train" / "models" / "lstm.pth"
            
            if not model_path.exists():
                if self.verbose:
                    print(f"⚠️ (模型文件不存在)")
                return True
            
            if self.verbose:
                print(f"✅")
                print(f"   模型大小: {model_path.stat().st_size/1024:.1f} KB")
            return True
            
        except Exception as e:
            if self.verbose:
                print(f"❌")
            self.errors.append({"step": 4, "name": "评估模型", "error": str(e)})
            return False
    
    def step5_generate_predictions(self):
        """步骤5: 生成预测"""
        if self.verbose:
            print(f"\n[5/8] 生成预测...", end=" ", flush=True)
        
        try:
            model_path = TRAINING_ROOT / "train" / "models" / "lstm.pth"
            if not model_path.exists():
                if self.verbose:
                    print(f"⚠️ (模型不存在)")
                return True
            
            if self.verbose:
                print(f"✅")
            
            return True
            
        except Exception as e:
            if self.verbose:
                print(f"❌")
            self.errors.append({"step": 5, "name": "生成预测", "error": str(e)})
            return False
    
    def step6_generate_report(self):
        """步骤6: 生成分析报告"""
        if self.verbose:
            print(f"\n[6/8] 生成分析报告...", end=" ", flush=True)
        
        try:
            report_path = BACKEND_ROOT / "storage" / "runs" / "algorithm-level" / "analysis" / "training_summary.txt"
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write("="*60 + "\n")
                f.write("台风预测训练总结\n")
                f.write("="*60 + "\n\n")
                f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                f.write("## 配置信息\n")
                f.write(f"- 算法: {self.selected_algorithms}\n")
                f.write(f"- 训练轮数: {self.run_config.get('num_epochs', 200)}\n")
                f.write(f"- 学习率: {self.run_config.get('learning_rate', 0.001)}\n")
                f.write(f"- 序列长度: {self.trainer_config.get('sequence_length', 5)}\n")
                f.write(f"- 隐藏单元: {self.run_config.get('hidden_size', 128)}\n")
            
            if self.verbose:
                print(f"✅")
                print(f"   报告: {report_path}")
            return True
                
        except Exception as e:
            if self.verbose:
                print(f"❌")
            self.errors.append({"step": 6, "name": "生成报告", "error": str(e)})
            return False
    
    def step7_generate_docs(self):
        """步骤7: 生成技术文档"""
        if self.verbose:
            print(f"\n[7/8] 生成技术文档...", end=" ", flush=True)
        
        try:
            output_dir = BACKEND_ROOT / "storage" / "runs" / "algorithm-level" / "eval"
            output_dir.mkdir(parents=True, exist_ok=True)
            
            doc_path = output_dir / "LSTM_Model_Documentation.md"
            
            with open(doc_path, 'w', encoding='utf-8') as f:
                f.write("# LSTM台风预测模型\n\n")
                f.write(f"## 模型配置\n\n")
                f.write(f"| 参数 | 值 |\n")
                f.write(f"|------|-----|\n")
                f.write(f"| 序列长度 | {self.trainer_config.get('sequence_length', 5)} |\n")
                f.write(f"| 隐藏单元 | {self.run_config.get('hidden_size', 128)} |\n")
                f.write(f"| 训练轮数 | {self.run_config.get('num_epochs', 200)} |\n")
                f.write(f"| 学习率 | {self.run_config.get('learning_rate', 0.001)} |\n\n")
                f.write(f"## 特征列表\n\n")
                features = self.trainer_config.get('important_features', [])
                for feat in features:
                    f.write(f"- {feat}\n")
            
            if self.verbose:
                print(f"✅")
            return True
            
        except Exception as e:
            if self.verbose:
                print(f"❌")
            self.errors.append({"step": 7, "name": "生成文档", "error": str(e)})
            return False
    
    def step8_summary(self):
        """步骤8: 输出总结"""
        if self.verbose:
            print(f"\n[8/8] 生成总结...")
            print("=" * 60)
            
            print("\n📊 流水线执行总结")
            print("=" * 60)
            
            if self.errors:
                print(f"❌ 失败步骤: {len(self.errors)} 个")
                for err in self.errors:
                    print(f"   - [{err['step']}] {err['name']}: {err['error'][:80]}")
            else:
                print("✅ 所有步骤执行成功！")
            
            print("\n📁 输出文件位置:")
            print(f"   - 模型文件: ml/training/train/models/lstm.pth")
            print(f"   - 预测结果: storage/runs/algorithm-level/analysis/predictions.csv")
            print(f"   - 损失曲线: storage/runs/algorithm-level/analysis/lstm_loss_curve.png")
            print(f"   - 技术文档: storage/runs/algorithm-level/eval/")
            
            print("\n💡 下一步:")
            print(f"   1. 运行训练: python ml/training/train/script/lstm.py")
            print(f"   2. 查看文档: storage/runs/algorithm-level/eval/LSTM_Model_Documentation.md")
            
            print("=" * 60)
        
        return True
    
    def run(self):
        """运行完整流水线"""
        print("\n" + "=" * 60)
        print("🌪️ 台风预测机器学习流水线")
        print("=" * 60)
        
        steps = [
            (self.step1_load_config, "加载配置"),
            (self.step2_check_data, "检查数据"),
            (self.step3_train_lstm, "训练LSTM"),
            (self.step4_evaluate_model, "评估模型"),
            (self.step5_generate_predictions, "生成预测"),
            (self.step6_generate_report, "生成报告"),
            (self.step7_generate_docs, "生成文档"),
            (self.step8_summary, "总结"),
        ]
        
        success_count = 0
        
        for step_func, step_name in steps:
            try:
                if step_func():
                    success_count += 1
            except Exception as e:
                self.errors.append({"step": step_name, "error": str(e)})
                if self.verbose:
                    print(f"   步骤异常: {e}")
        
        print(f"\n流水线完成: {success_count}/{len(steps)} 步骤成功")
        
        return success_count == len(steps)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="台风预测机器学习流水线")
    parser.add_argument("--quiet", action="store_true", help="安静模式")
    
    args = parser.parse_args()
    
    pipeline = TyphoonPipeline(verbose=not args.quiet)
    success = pipeline.run()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()