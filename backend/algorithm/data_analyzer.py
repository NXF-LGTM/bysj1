#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
台风数据特征分析工具 - 优化版
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from pathlib import Path

# ========== 配置 ==========
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))   # backend/algorithm/
BACKEND_ROOT = os.path.dirname(SCRIPT_DIR)                  # backend/
DATA_DIR = os.path.join(BACKEND_ROOT, "storage", "datasets")
OUTPUT_DIR = os.path.join(BACKEND_ROOT, "storage", "runs")

# 采样配置（数据太大时使用）
MAX_SAMPLES = 5000  # 最大采样数
MAX_TYPHOONS = 20   # 最多显示的台风数

# 设置中文字体
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False


def ensure_dir(path):
    """确保目录存在"""
    os.makedirs(path, exist_ok=True)


def load_data(file_path, sample=True):
    """加载数据，支持采样"""
    if not os.path.exists(file_path):
        print(f"文件不存在: {file_path}")
        return None
    
    df = pd.read_csv(file_path)
    
    # 经度转换
    if 'LON' in df.columns:
        df['LON'] = df['LON'].apply(lambda x: x - 360 if x > 180 else x)
    
    # 采样
    if sample and len(df) > MAX_SAMPLES:
        df = df.sample(n=MAX_SAMPLES, random_state=42)
        print(f"  采样后: {len(df)} 行 (原始: {len(df)})")
    
    print(f"  加载成功: {len(df)} 行")
    return df


def plot_typhoon_trajectories(df, output_dir, dataset_name):
    """绘制台风路径图"""
    if 'SID' not in df.columns or 'LAT' not in df.columns or 'LON' not in df.columns:
        print("  跳过路径图: 缺少必要列")
        return
    
    try:
        plt.figure(figsize=(14, 10))
        
        # 获取前 MAX_TYPHOONS 个台风
        typhoons = df['SID'].unique()[:MAX_TYPHOONS]
        
        # 设置地图范围
        plt.xlim(100, 180)
        plt.ylim(0, 50)
        
        # 经纬线
        for lat in range(0, 55, 10):
            plt.axhline(y=lat, color='gray', linestyle='--', alpha=0.3, linewidth=0.5)
        for lon in range(100, 185, 10):
            plt.axvline(x=lon, color='gray', linestyle='--', alpha=0.3, linewidth=0.5)
        
        colors = plt.cm.tab10(np.linspace(0, 1, len(typhoons)))
        
        for i, sid in enumerate(typhoons):
            typhoon_data = df[df['SID'] == sid].sort_values('ISO_TIME')
            if len(typhoon_data) < 2:
                continue
            
            lons = typhoon_data['LON'].values
            lats = typhoon_data['LAT'].values
            
            plt.plot(lons, lats, 'o-', color=colors[i], linewidth=1.5, 
                    markersize=4, label=str(sid), alpha=0.8)
            plt.plot(lons[0], lats[0], 'go', markersize=8, alpha=0.8)
            plt.plot(lons[-1], lats[-1], 'ro', markersize=8, alpha=0.8)
        
        plt.xlabel('经度 (°)', fontsize=12)
        plt.ylabel('纬度 (°)', fontsize=12)
        plt.title(f'台风路径图 ({dataset_name})', fontsize=14, fontweight='bold')
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8)
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        filename = os.path.join(output_dir, f"{dataset_name}_typhoon_trajectories.png")
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"  ✅ 台风路径图: {filename}")
        
    except Exception as e:
        print(f"  ⚠️ 路径图生成失败: {e}")
        plt.close()


def plot_intensity_distribution(df, output_dir, dataset_name):
    """绘制强度分布图"""
    if 'INTENSITY_CLASS' not in df.columns:
        print("  跳过强度分布图: 缺少强度列")
        return
    
    try:
        plt.figure(figsize=(12, 5))
        
        intensity_counts = df['INTENSITY_CLASS'].value_counts()
        
        # 柱状图
        plt.subplot(1, 2, 1)
        colors = plt.cm.RdYlGn_r(np.linspace(0, 1, len(intensity_counts)))
        bars = plt.bar(range(len(intensity_counts)), intensity_counts.values, color=colors)
        plt.title('台风强度分布', fontsize=12)
        plt.xlabel('强度等级', fontsize=10)
        plt.ylabel('记录数', fontsize=10)
        plt.xticks(range(len(intensity_counts)), intensity_counts.index, rotation=45, ha='right')
        
        for bar, val in zip(bars, intensity_counts.values):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                    str(val), ha='center', va='bottom', fontsize=9)
        
        # 饼图
        plt.subplot(1, 2, 2)
        plt.pie(intensity_counts.values, labels=intensity_counts.index, autopct='%1.1f%%',
                colors=colors, startangle=90)
        plt.title('台风强度占比', fontsize=12)
        
        plt.tight_layout()
        
        filename = os.path.join(output_dir, f"{dataset_name}_intensity_distribution.png")
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"  ✅ 强度分布图: {filename}")
        
    except Exception as e:
        print(f"  ⚠️ 强度分布图失败: {e}")
        plt.close()


def plot_feature_distributions(df, output_dir, dataset_name):
    """绘制特征分布图"""
    features = ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'STORM_SPEED']
    available = [f for f in features if f in df.columns]
    
    if not available:
        return
    
    try:
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        axes = axes.flatten()
        
        for i, feature in enumerate(available):
            ax = axes[i]
            data = df[feature].dropna()
            
            if len(data) == 0:
                ax.text(0.5, 0.5, '无数据', ha='center', va='center')
                continue
            
            ax.hist(data, bins=30, alpha=0.7, color='steelblue', edgecolor='black', linewidth=0.5)
            ax.set_title(f'{feature} 分布', fontsize=12, fontweight='bold')
            ax.set_xlabel(feature, fontsize=10)
            ax.set_ylabel('频次', fontsize=10)
            ax.grid(True, alpha=0.3)
            
            stats_text = f'均值: {data.mean():.2f}\n标准差: {data.std():.2f}'
            ax.text(0.95, 0.95, stats_text, transform=ax.transAxes,
                   fontsize=8, verticalalignment='top', horizontalalignment='right',
                   bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        for i in range(len(available), len(axes)):
            axes[i].set_visible(False)
        
        plt.suptitle(f'台风特征分布 ({dataset_name})', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        filename = os.path.join(output_dir, f"{dataset_name}_feature_distributions.png")
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"  ✅ 特征分布图: {filename}")
        
    except Exception as e:
        print(f"  ⚠️ 特征分布图失败: {e}")
        plt.close()


def plot_correlation_matrix(df, output_dir, dataset_name):
    """绘制相关性矩阵"""
    numeric_cols = ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR']
    available = [col for col in numeric_cols if col in df.columns]
    
    if len(available) < 2:
        return
    
    try:
        corr_matrix = df[available].corr()
        
        plt.figure(figsize=(10, 8))
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0,
                   square=True, fmt='.2f', linewidths=0.5)
        plt.title(f'特征相关性矩阵 ({dataset_name})', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        filename = os.path.join(output_dir, f"{dataset_name}_correlation_matrix.png")
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"  ✅ 相关性矩阵: {filename}")
        
    except Exception as e:
        print(f"  ⚠️ 相关性矩阵失败: {e}")
        plt.close()


def generate_stats(df, dataset_name):
    """生成统计信息"""
    stats = {
        'dataset': dataset_name,
        'rows': len(df),
        'cols': len(df.columns),
        'typhoons': df['SID'].nunique() if 'SID' in df.columns else 0,
    }
    
    if 'ISO_TIME' in df.columns:
        try:
            times = pd.to_datetime(df['ISO_TIME'])
            stats['time_start'] = times.min().strftime('%Y-%m-%d')
            stats['time_end'] = times.max().strftime('%Y-%m-%d')
        except:
            pass
    
    return stats


def analyze_dataset(file_path, dataset_name, output_dir):
    """分析单个数据集"""
    print(f"\n{'='*60}")
    print(f"分析: {dataset_name}")
    print(f"{'='*60}")
    
    df = load_data(file_path, sample=True)
    if df is None:
        return
    
    # 创建子目录
    dataset_output = os.path.join(output_dir, dataset_name)
    ensure_dir(dataset_output)
    
    # 生成图表
    print("生成图表...")
    plot_typhoon_trajectories(df, dataset_output, dataset_name)
    plot_intensity_distribution(df, dataset_output, dataset_name)
    plot_feature_distributions(df, dataset_output, dataset_name)
    plot_correlation_matrix(df, dataset_output, dataset_name)
    
    # 生成统计报告
    stats = generate_stats(df, dataset_name)
    
    # 保存统计信息
    report_path = os.path.join(dataset_output, f"{dataset_name}_stats.txt")
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("="*60 + "\n")
        f.write(f"台风数据统计报告 - {dataset_name}\n")
        f.write("="*60 + "\n\n")
        f.write(f"记录数: {stats['rows']:,}\n")
        f.write(f"特征数: {stats['cols']}\n")
        f.write(f"台风数: {stats['typhoons']}\n")
        if 'time_start' in stats:
            f.write(f"时间范围: {stats['time_start']} 至 {stats['time_end']}\n")
    
    print(f"✅ 统计报告: {report_path}")


def analyze_all_datasets():
    """分析所有数据集"""
    print("="*60)
    print("🌪️ 台风数据批量分析")
    print("="*60)
    print(f"数据目录: {DATA_DIR}")
    print(f"输出目录: {OUTPUT_DIR}")
    
    ensure_dir(OUTPUT_DIR)
    
    # 要分析的数据集
    datasets = ['train.csv', 'val.csv', 'test.csv', 'data.csv']
    
    for filename in datasets:
        file_path = os.path.join(DATA_DIR, filename)
        if os.path.exists(file_path):
            dataset_name = filename.replace('.csv', '')
            analyze_dataset(file_path, dataset_name, OUTPUT_DIR)
        else:
            print(f"⚠️ 文件不存在: {filename}")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="台风数据分析工具")
    parser.add_argument("--single", "-s", help="分析单个文件")
    parser.add_argument("--all", action="store_true", help="分析所有文件")
    
    args = parser.parse_args()
    
    if args.single:
        file_path = args.single
        if not os.path.isabs(file_path):
            file_path = os.path.join(DATA_DIR, file_path)
        dataset_name = os.path.basename(file_path).replace('.csv', '')
        analyze_dataset(file_path, dataset_name, OUTPUT_DIR)
    else:
        analyze_all_datasets()


if __name__ == "__main__":
    main()