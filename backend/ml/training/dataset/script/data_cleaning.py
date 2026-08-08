#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
台风数据清洗工具 - 支持清洗 train.csv、val.csv、test.csv
功能：标准化格式、处理缺失值、经度转换、异常值处理
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

# ============================================================
# 🔧 配置区域
# ============================================================

# 路径推导（文件位于 backend/ml/training/dataset/script/data_cleaning.py）
script_dir = os.path.dirname(os.path.abspath(__file__))   # backend/ml/training/dataset/script
TRAINING_ROOT = os.path.dirname(os.path.dirname(script_dir))  # backend/ml/training
BACKEND_ROOT = os.path.dirname(os.path.dirname(TRAINING_ROOT))  # backend/

# 输入输出路径配置（原始数据输入 & 清洗后输出 -> storage/datasets/raw）
PROCESSED_DIR = os.path.join(BACKEND_ROOT, "storage", "datasets", "raw", "processed")
OUTPUT_DIR = os.path.join(BACKEND_ROOT, "storage", "datasets", "raw", "cleaned")

# 需要清洗的文件列表
FILES_TO_CLEAN = ['train.csv', 'val.csv', 'test.csv']

# 清洗参数
NORMALIZE_LON = True
FILL_MISSING = True
HANDLE_OUTLIERS = True
DROP_DUPLICATES = True
SORT_DATA = True

# 数值特征列
NUMERIC_FEATURES = ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR']

# 标签列
LABEL_COLUMNS = ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES']

# ============================================================

# 获取项目根目录
script_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(os.path.dirname(script_dir))  # algorithm
project_root = os.path.dirname(root_dir)  # BYSJ

print(f"项目根目录: {project_root}")


class TyphoonDataCleaner:
    """台风数据清洗器"""
    
    def __init__(self, input_path, output_path=None, dataset_name=None):
        self.input_path = input_path
        self.dataset_name = dataset_name or os.path.basename(input_path).replace('.csv', '')
        
        if output_path:
            self.output_path = output_path
        else:
            output_dir = os.path.join(project_root, OUTPUT_DIR)
            os.makedirs(output_dir, exist_ok=True)
            self.output_path = os.path.join(output_dir, f"{self.dataset_name}.csv")
        
        self.df = None
        self.stats = {}
        
    def load_data(self):
        """加载数据"""
        print(f"\n📂 加载文件: {self.input_path}")
        
        if not os.path.exists(self.input_path):
            print(f"❌ 文件不存在")
            return False
        
        try:
            encodings = ['utf-8', 'utf-8-sig', 'gbk', 'gb2312', 'latin1']
            for encoding in encodings:
                try:
                    self.df = pd.read_csv(self.input_path, encoding=encoding)
                    print(f"✅ 加载成功 (编码: {encoding})")
                    break
                except UnicodeDecodeError:
                    continue
            
            print(f"   形状: {self.df.shape}")
            self.stats['initial_rows'] = len(self.df)
            return True
            
        except Exception as e:
            print(f"❌ 加载失败: {e}")
            return False
    
    def normalize_longitude(self):
        """标准化经度"""
        if not NORMALIZE_LON or 'LON' not in self.df.columns:
            return self
        
        if self.df['LON'].max() > 180:
            self.df['LON'] = self.df['LON'].apply(lambda x: x - 360 if x > 180 else x)
            print(f"📍 经度已转换")
        return self
    
    def fill_missing_values(self):
        """填充缺失值"""
        if not FILL_MISSING:
            return self
        
        print("\n📊 处理缺失值...")
        
        for col in NUMERIC_FEATURES:
            if col in self.df.columns:
                missing = self.df[col].isna().sum()
                if missing > 0:
                    self.df[col] = self.df[col].ffill().bfill().fillna(0)
                    print(f"   {col}: 填充 {missing} 个")
        
        for col in ['SID', 'NAME', 'INTENSITY_CLASS']:
            if col in self.df.columns:
                missing = self.df[col].isna().sum()
                if missing > 0:
                    self.df[col] = self.df[col].ffill().bfill().fillna('UNKNOWN')
                    print(f"   {col}: 填充 {missing} 个")
        
        return self
    
    def handle_outliers(self):
        """处理异常值"""
        if not HANDLE_OUTLIERS:
            return self
        
        print("\n⚠️ 处理异常值...")
        
        # 纬度
        if 'LAT' in self.df.columns:
            invalid = self.df[(self.df['LAT'] < -90) | (self.df['LAT'] > 90)].index
            if len(invalid) > 0:
                self.df.loc[invalid, 'LAT'] = self.df['LAT'].median()
                print(f"   LAT: 修正 {len(invalid)} 个")
        
        # 经度
        if 'LON' in self.df.columns:
            invalid = self.df[(self.df['LON'] < -180) | (self.df['LON'] > 180)].index
            if len(invalid) > 0:
                self.df.loc[invalid, 'LON'] = self.df['LON'].median()
                print(f"   LON: 修正 {len(invalid)} 个")
        
        # 风速
        if 'WMO_WIND' in self.df.columns:
            invalid = self.df[(self.df['WMO_WIND'] < 0) | (self.df['WMO_WIND'] > 200)].index
            if len(invalid) > 0:
                self.df.loc[invalid, 'WMO_WIND'] = self.df['WMO_WIND'].median()
                print(f"   WMO_WIND: 修正 {len(invalid)} 个")
        
        # 气压
        if 'WMO_PRES' in self.df.columns:
            invalid = self.df[(self.df['WMO_PRES'] < 800) | (self.df['WMO_PRES'] > 1100)].index
            if len(invalid) > 0:
                self.df.loc[invalid, 'WMO_PRES'] = self.df['WMO_PRES'].median()
                print(f"   WMO_PRES: 修正 {len(invalid)} 个")
        
        return self
    
    def remove_duplicates(self):
        """删除重复行"""
        if not DROP_DUPLICATES:
            return self
        
        before = len(self.df)
        if 'SID' in self.df.columns and 'ISO_TIME' in self.df.columns:
            self.df = self.df.drop_duplicates(subset=['SID', 'ISO_TIME'])
        else:
            self.df = self.df.drop_duplicates()
        
        removed = before - len(self.df)
        if removed > 0:
            print(f"\n🗑️ 删除 {removed} 条重复记录")
        return self
    
    def sort_data(self):
        """排序"""
        if not SORT_DATA:
            return self
        
        if 'SID' in self.df.columns and 'ISO_TIME' in self.df.columns:
            self.df = self.df.sort_values(['SID', 'ISO_TIME'])
            print(f"\n📋 已按台风ID和时间排序")
        return self
    
    def validate_data(self):
        """验证数据"""
        print("\n✅ 验证数据...")
        
        if 'SID' in self.df.columns:
            print(f"   台风数量: {self.df['SID'].nunique()}")
        
        for col in LABEL_COLUMNS:
            if col in self.df.columns:
                missing = self.df[col].isna().sum()
                if missing > 0:
                    print(f"   ⚠️ {col} 仍有 {missing} 个缺失值")
        
        print("   ✅ 验证完成")
        return self
    
    def generate_report(self):
        """生成报告"""
        print("\n" + "="*60)
        print(f"📊 清洗报告 - {self.dataset_name}")
        print("="*60)
        print(f"原始行数: {self.stats.get('initial_rows', 0)}")
        print(f"最终行数: {len(self.df)}")
        if 'SID' in self.df.columns:
            print(f"台风数量: {self.df['SID'].nunique()}")
        print("="*60)
        return self
    
    def save(self):
        """保存数据"""
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        self.df.to_csv(self.output_path, index=False, encoding='utf-8-sig')
        print(f"\n💾 已保存: {self.output_path}")
        return self
    
    def run(self):
        """运行完整清洗"""
        print("\n" + "="*60)
        print(f"🌪️ 清洗: {self.dataset_name}")
        print("="*60)
        
        if not self.load_data():
            return None
        
        (self.normalize_longitude()
         .fill_missing_values()
         .handle_outliers()
         .remove_duplicates()
         .sort_data()
         .validate_data()
         .generate_report()
         .save())
        
        return self.df


def clean_all_files():
    """清洗所有文件"""
    print("="*60)
    print("🌪️ 批量清洗台风数据")
    print("="*60)
    
    input_dir = os.path.join(project_root, PROCESSED_DIR)
    output_dir = os.path.join(project_root, OUTPUT_DIR)
    
    print(f"输入目录: {input_dir}")
    print(f"输出目录: {output_dir}")
    
    if not os.path.exists(input_dir):
        print(f"❌ 输入目录不存在")
        return
    
    for f in os.listdir(input_dir):
        print(f"   - {f}")
    
    for filename in FILES_TO_CLEAN:
        input_path = os.path.join(input_dir, filename)
        if os.path.exists(input_path):
            cleaner = TyphoonDataCleaner(
                input_path=input_path,
                output_path=os.path.join(output_dir, filename),
                dataset_name=filename.replace('.csv', '')
            )
            cleaner.run()
        else:
            print(f"❌ 文件不存在: {filename}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="台风数据清洗工具")
    parser.add_argument("--all", action="store_true", help="清洗所有文件")
    parser.add_argument("--file", "-f", help="清洗单个文件")
    
    args = parser.parse_args()
    
    if args.file:
        input_path = args.file
        if not os.path.isabs(input_path):
            input_path = os.path.join(project_root, PROCESSED_DIR, input_path)
        cleaner = TyphoonDataCleaner(input_path=input_path)
        cleaner.run()
    else:
        clean_all_files()