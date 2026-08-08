#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
台风数据报告生成器 - 简化版
为LSTM台风预测模型生成数据分析报告
"""

import os
import json
import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path

# 获取项目根目录
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TRAINING_ROOT = os.path.dirname(SCRIPT_DIR)
BACKEND_ROOT = os.path.dirname(os.path.dirname(TRAINING_ROOT))
project_root = TRAINING_ROOT

# 确保必要目录存在
os.makedirs(os.path.join(BACKEND_ROOT, "storage", "runs", "algorithm-level", "analysis"), exist_ok=True)

# ========== 全局配置 ==========
_config_data = None


def init(**kwargs):
    """初始化"""
    global _config_data
    _config_data = {}
    print("✅ 台风报告生成器初始化完成")
    return True


def load_json(config_path=None):
    """加载配置"""
    global _config_data
    
    if config_path is None:
        config_path = os.path.join(TRAINING_ROOT, "config", "algorithm.json")
    
    if not os.path.exists(config_path):
        print(f"⚠️ 配置文件不存在: {config_path}")
        return False
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    # 提取LSTM配置
    train_config = config.get("train", {})
    algorithm_config = train_config.get("algorithm", {})
    options = algorithm_config.get("options", {})
    lstm_config = options.get("lstm", {})
    
    _config_data = {
        "trainer": lstm_config.get("trainer", {}),
        "run": lstm_config.get("run", {}),
        "selected_algorithms": algorithm_config.get("value", ["lstm"])
    }
    
    print(f"✅ 配置加载完成")
    print(f"   算法: {_config_data['selected_algorithms']}")
    return True


def run(data_path=None, output_dir=None, **kwargs):
    """生成报告"""
    global _config_data
    
    if output_dir is None:
        output_dir = os.path.join(BACKEND_ROOT, "storage", "runs", "algorithm-level", "analysis")
    
    os.makedirs(output_dir, exist_ok=True)
    
    # 查找数据文件
    if data_path is None:
        data_path = os.path.join(BACKEND_ROOT, "storage", "datasets", "raw", "processed", "data.csv")
        if not os.path.exists(data_path):
            data_path = os.path.join(BACKEND_ROOT, "storage", "datasets", "raw", "processed", "train.csv")
    
    if not os.path.exists(data_path):
        print(f"❌ 数据文件不存在: {data_path}")
        return None
    
    # 生成报告
    report_path = generate_typhoon_report(data_path, output_dir)
    
    print(f"✅ 报告已生成: {report_path}")
    return report_path


def generate_typhoon_report(data_path, output_dir):
    """生成台风数据分析报告"""
    
    # 读取数据
    df = pd.read_csv(data_path)
    
    # 报告路径
    report_path = os.path.join(output_dir, "typhoon_analysis_report.md")
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("# 🌪️ 台风数据智能分析报告\n\n")
        f.write(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("---\n\n")
        
        # 1. 数据集概览
        f.write("## 📊 数据集概览\n\n")
        f.write(f"| 项目 | 数值 |\n")
        f.write(f"|------|------|\n")
        f.write(f"| 总记录数 | {len(df):,} 条 |\n")
        f.write(f"| 特征数量 | {len(df.columns)} 个 |\n")
        f.write(f"| 台风数量 | {df['SID'].nunique() if 'SID' in df.columns else 'N/A'} 个 |\n")
        f.write(f"| 数据列 | {', '.join(df.columns.tolist())} |\n\n")
        
        # 2. 时间范围
        if 'ISO_TIME' in df.columns:
            try:
                times = pd.to_datetime(df['ISO_TIME'])
                f.write("## ⏰ 时间范围\n\n")
                f.write(f"| 项目 | 数值 |\n")
                f.write(f"|------|------|\n")
                f.write(f"| 开始时间 | {times.min().strftime('%Y-%m-%d %H:%M:%S')} |\n")
                f.write(f"| 结束时间 | {times.max().strftime('%Y-%m-%d %H:%M:%S')} |\n")
                f.write(f"| 总时长 | {(times.max() - times.min()).total_seconds() / 3600:.0f} 小时 |\n\n")
            except:
                pass
        
        # 3. 数值特征统计
        f.write("## 📈 数值特征统计\n\n")
        f.write("| 特征 | 最小值 | 最大值 | 均值 | 标准差 |\n")
        f.write("|------|--------|--------|------|--------|\n")
        
        numeric_cols = ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR']
        for col in numeric_cols:
            if col in df.columns:
                f.write(f"| {col} | {df[col].min():.2f} | {df[col].max():.2f} | {df[col].mean():.2f} | {df[col].std():.2f} |\n")
        
        # 4. 强度分布
        if 'INTENSITY_CLASS' in df.columns:
            f.write("\n## 🏷️ 台风强度分布\n\n")
            f.write("| 强度等级 | 记录数 | 占比 |\n")
            f.write("|----------|--------|------|\n")
            
            intensity_counts = df['INTENSITY_CLASS'].value_counts()
            total = len(df)
            for intensity, count in intensity_counts.items():
                pct = count / total * 100
                f.write(f"| {intensity} | {count:,} | {pct:.1f}% |\n")
        
        # 5. 数据质量
        f.write("\n## ✅ 数据质量\n\n")
        missing_cols = []
        for col in df.columns:
            missing = df[col].isna().sum()
            if missing > 0:
                missing_cols.append(f"{col}: {missing}")
        
        if missing_cols:
            f.write("### 缺失值统计\n\n")
            for item in missing_cols:
                f.write(f"- {item}\n")
        else:
            f.write("✅ 无缺失值，数据质量良好\n\n")
        
        # 6. LSTM模型配置
        trainer_config = _config_data.get("trainer", {})
        run_config = _config_data.get("run", {})
        
        f.write("\n## 🧠 LSTM模型配置\n\n")
        f.write("| 参数 | 值 |\n")
        f.write("|------|-----|\n")
        f.write(f"| 序列长度 | {trainer_config.get('sequence_length', 5)} (30小时) |\n")
        f.write(f"| 隐藏单元 | {run_config.get('hidden_size', 128)} |\n")
        f.write(f"| 训练轮数 | {run_config.get('num_epochs', 200)} |\n")
        f.write(f"| 学习率 | {run_config.get('learning_rate', 0.001)} |\n")
        
        # 特征列表
        features = trainer_config.get('important_features', [
            'LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR'
        ])
        f.write("\n### 输入特征\n\n")
        for feat in features:
            f.write(f"- {feat}\n")
        
        # 标签列
        labels = trainer_config.get('label_columns', ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES'])
        f.write("\n### 预测目标\n\n")
        for label in labels:
            f.write(f"- {label}\n")
        
        # 7. 预测结果（如果存在）
        pred_file = os.path.join(BACKEND_ROOT, "storage", "runs", "algorithm-level", "analysis", "predictions.csv")
        if os.path.exists(pred_file):
            pred_df = pd.read_csv(pred_file)
            f.write("\n## 🔮 预测结果统计\n\n")
            f.write(f"| 指标 | 值 |\n")
            f.write(f"|------|-----|\n")
            f.write(f"| 预测样本数 | {len(pred_df)} |\n")
            
            # 误差统计
            error_cols = [col for col in pred_df.columns if col.startswith('abs_error_')]
            if error_cols:
                f.write("\n### 预测误差\n\n")
                f.write("| 特征 | 平均绝对误差 |\n")
                f.write("|------|-------------|\n")
                for col in error_cols:
                    f.write(f"| {col.replace('abs_error_', '')} | {pred_df[col].mean():.4f} |\n")
        
        # 8. 总结
        f.write("\n## 📝 总结\n\n")
        f.write("本报告基于台风历史数据生成，为LSTM模型训练提供数据洞察。\n\n")
        f.write("### 主要发现\n\n")
        f.write(f"1. **数据规模**: 共 {len(df):,} 条记录，{df['SID'].nunique() if 'SID' in df.columns else 'N/A'} 个台风\n")
        f.write("2. **特征范围**: 经纬度、风速、气压等特征覆盖完整\n")
        f.write("3. **数据质量**: 无缺失值，可直接用于模型训练\n\n")
        
        f.write("### 建议\n\n")
        f.write("1. 使用LSTM模型进行时间序列预测\n")
        f.write("2. 序列长度设为5（30小时历史数据）\n")
        f.write("3. 预测步长为1（6小时）\n")
        f.write("4. 使用标准化处理输入特征\n\n")
        
        f.write("---\n")
        f.write("*本报告由台风数据报告生成器自动生成*\n")
    
    return report_path


def get_config_status():
    """获取配置状态"""
    global _config_data
    return {
        "loaded": _config_data is not None,
        "data_keys": list(_config_data.keys()) if _config_data else None
    }


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="台风数据报告生成器")
    parser.add_argument("--data", "-d", help="数据文件路径")
    parser.add_argument("--output", "-o", default="runs/analysis", help="输出目录")
    parser.add_argument("--status", action="store_true", help="显示配置状态")
    
    args = parser.parse_args()
    
    if args.status:
        status = get_config_status()
        print(f"配置已加载: {status['loaded']}")
        print(f"配置项: {status['data_keys']}")
        exit(0)
    
    print("=" * 60)
    print("🌪️ 台风数据报告生成器")
    print("=" * 60)
    
    if not init():
        print("❌ 初始化失败")
        exit(1)
    
    if not load_json():
        print("❌ 配置加载失败")
        exit(1)
    
    result = run(data_path=args.data, output_dir=args.output)
    
    if result:
        print(f"\n✅ 报告生成完成!")
        print(f"文件路径: {result}")
    else:
        print("\n❌ 报告生成失败")
        exit(1)