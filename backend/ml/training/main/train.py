#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LSTM 台风预测模型训练器
使用 LSTM 模型进行台风路径和强度预测
"""

import os
import sys
import logging

# ============================================================
# 🔧 配置区域
# ============================================================

# 获取项目根目录（文件位于 backend/ml/training/main/train.py）
script_dir = os.path.dirname(os.path.abspath(__file__))   # backend/ml/training/main
TRAINING_ROOT = os.path.dirname(script_dir)                # backend/ml/training （原 root_dir = algorithm/）
BACKEND_ROOT = os.path.dirname(os.path.dirname(TRAINING_ROOT))  # backend/

# 📊 数据配置（集中放到 storage/datasets 下）
DATA_PATH = os.path.join(BACKEND_ROOT, "storage", "datasets", "raw", "processed", "data.csv")

# ============================================================

root_dir = TRAINING_ROOT  # 向后兼容（self.root_dir 指向训练模块根）

# 添加项目路径
sys.path.insert(0, TRAINING_ROOT)
sys.path.insert(0, os.path.join(TRAINING_ROOT, "train", "script"))

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger("lstm_trainer")


def ensure_torch_environment():
    try:
        import torch
        print(f"✅ PyTorch 版本: {torch.__version__}")
        return True
    except ImportError:
        print("❌ 当前 Python 环境缺少 `torch`。")
        return False


class LSTMTrainer:
    def __init__(self, verbose=True):
        self.root_dir = root_dir
        self.verbose = verbose
        
        if self.verbose:
            print("=" * 60)
            print("🌪️ LSTM 台风预测模型训练器")
            print("=" * 60)

    def show_config(self):
        print("\n📋 训练配置:")
        print("-" * 40)
        print(f"   📊 数据文件: {DATA_PATH}")
        print("   🔧 特征列: 7 个")
        print("   🎯 目标列: ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES']")
        print("   📏 序列长度: 5")
        print("   🧠 隐藏单元: 128")
        print("   🔄 训练轮数: 200")
        print("   📈 学习率: 0.001")
        print("-" * 40)

    def train(self):
        try:
            if self.verbose:
                print("\n🚀 开始训练...")
                self.show_config()

            # 导入 LSTM 模块中的 Trainer
            from lstm import Trainer
            
            # 直接创建 Trainer 实例（不需要传参，因为 lstm.py 中的 Trainer 已内置配置）
            trainer = Trainer()
            model = trainer.run()

            if self.verbose:
                print("\n✅ 训练完成！")
            return True

        except Exception as e:
            print(f"❌ 训练失败: {e}")
            import traceback
            traceback.print_exc()
            return False

    def show_status(self):
        print("=" * 60)
        print("🎯 LSTM 模型训练状态")
        print("=" * 60)
        models_dir = os.path.join(self.root_dir, "train", "models")
        model_exists = os.path.exists(os.path.join(models_dir, "lstm.pth"))
        print(f"\n📁 模型状态:")
        print(f"   🧠 LSTM 模型: {'✅ 已训练' if model_exists else '❌ 未训练'}")
        if model_exists:
            model_path = os.path.join(models_dir, "lstm.pth")
            print(f"   📦 模型大小: {os.path.getsize(model_path)/1024/1024:.2f} MB")
        print("=" * 60)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="LSTM 台风预测模型训练器")
    parser.add_argument("--status", action="store_true", help="显示训练状态")
    parser.add_argument("--quiet", "-q", action="store_true", help="静默模式")
    args = parser.parse_args()

    if args.status:
        trainer = LSTMTrainer(verbose=not args.quiet)
        trainer.show_status()
        return

    if not ensure_torch_environment():
        sys.exit(1)

    trainer = LSTMTrainer(verbose=not args.quiet)
    success = trainer.train()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()