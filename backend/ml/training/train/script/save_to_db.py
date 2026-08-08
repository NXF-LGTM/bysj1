#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将 LSTM 预测结果保存到数据库 - 优化版
"""

import os
import sys
import django
import pandas as pd
from datetime import datetime

# 设置Django环境（使用相对路径）
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TRAINING_ROOT = os.path.dirname(os.path.dirname(_SCRIPT_DIR))
BACKEND_ROOT = os.path.dirname(os.path.dirname(TRAINING_ROOT))
_PROJECT_ROOT = BACKEND_ROOT
sys.path.append(os.path.join(BACKEND_ROOT, 'apps'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.db import connection


def save_to_database():
    """保存预测结果到数据库"""
    
    csv_path = os.path.join(BACKEND_ROOT, 'storage', 'runs', 'algorithm-level', 'analysis', 'predictions.csv')
    
    if not os.path.exists(csv_path):
        print(f"错误: 找不到文件 {csv_path}")
        return False
    
    # 读取CSV
    df = pd.read_csv(csv_path)
    print(f"\n读取文件: {csv_path}")
    print(f"总记录数: {len(df)}")
    print(f"列名: {df.columns.tolist()}")
    
    # 计算误差和绝对误差
    df['error_lat'] = df['pred_lat'] - df['true_lat']
    df['error_lon'] = df['pred_lon'] - df['true_lon']
    df['error_wind'] = df['pred_wind'] - df['true_wind']
    df['error_pres'] = df['pred_pres'] - df['true_pres']
    
    df['abs_error_lat'] = df['error_lat'].abs()
    df['abs_error_lon'] = df['error_lon'].abs()
    df['abs_error_wind'] = df['error_wind'].abs()
    df['abs_error_pres'] = df['error_pres'].abs()
    
    # 创建或清空表
    with connection.cursor() as cursor:
        # 可选：删除旧表重新开始
        cursor.execute("DROP TABLE IF EXISTS prediction_results")
        
        # 创建新表
        cursor.execute("""
            CREATE TABLE prediction_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                typhoon_id VARCHAR(50),
                true_lat FLOAT,
                true_lon FLOAT,
                true_wind FLOAT,
                true_pres FLOAT,
                pred_lat FLOAT,
                pred_lon FLOAT,
                pred_wind FLOAT,
                pred_pres FLOAT,
                error_lat FLOAT,
                error_lon FLOAT,
                error_wind FLOAT,
                error_pres FLOAT,
                abs_error_lat FLOAT,
                abs_error_lon FLOAT,
                abs_error_wind FLOAT,
                abs_error_pres FLOAT,
                created_at DATETIME
            )
        """)
        print("✅ 已创建 prediction_results 表")
    
    # 批量插入数据（更高效）
    saved_count = 0
    batch_size = 1000
    batch_data = []
    
    for _, row in df.iterrows():
        batch_data.append((
            str(row['typhoon_id']),
            float(row['true_lat']),
            float(row['true_lon']),
            float(row['true_wind']),
            float(row['true_pres']),
            float(row['pred_lat']),
            float(row['pred_lon']),
            float(row['pred_wind']),
            float(row['pred_pres']),
            float(row['error_lat']),
            float(row['error_lon']),
            float(row['error_wind']),
            float(row['error_pres']),
            float(row['abs_error_lat']),
            float(row['abs_error_lon']),
            float(row['abs_error_wind']),
            float(row['abs_error_pres']),
            datetime.now()
        ))
        
        # 批量插入
        if len(batch_data) >= batch_size:
            with connection.cursor() as cursor:
                cursor.executemany("""
                    INSERT INTO prediction_results (
                        typhoon_id, true_lat, true_lon, true_wind, true_pres,
                        pred_lat, pred_lon, pred_wind, pred_pres,
                        error_lat, error_lon, error_wind, error_pres,
                        abs_error_lat, abs_error_lon, abs_error_wind, abs_error_pres,
                        created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, batch_data)
            saved_count += len(batch_data)
            batch_data = []
            print(f"  已保存 {saved_count}/{len(df)} 条记录...")
    
    # 保存剩余数据
    if batch_data:
        with connection.cursor() as cursor:
            cursor.executemany("""
                INSERT INTO prediction_results (
                    typhoon_id, true_lat, true_lon, true_wind, true_pres,
                    pred_lat, pred_lon, pred_wind, pred_pres,
                    error_lat, error_lon, error_wind, error_pres,
                    abs_error_lat, abs_error_lon, abs_error_wind, abs_error_pres,
                    created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, batch_data)
        saved_count += len(batch_data)
    
    print(f"\n✅ 已保存 {saved_count} 条记录到 prediction_results 表")
    return True


def show_detailed_stats():
    """显示详细统计信息"""
    print("\n" + "=" * 60)
    print("详细统计信息")
    print("=" * 60)
    
    csv_path = os.path.join(BACKEND_ROOT, 'storage', 'runs', 'algorithm-level', 'analysis', 'predictions.csv')
    df = pd.read_csv(csv_path)
    
    # 计算误差
    df['error_lat'] = df['pred_lat'] - df['true_lat']
    df['error_lon'] = df['pred_lon'] - df['true_lon']
    df['error_wind'] = df['pred_wind'] - df['true_wind']
    df['error_pres'] = df['pred_pres'] - df['true_pres']
    
    print(f"\n📊 数据集概览:")
    print(f"  总预测数: {len(df):,}")
    print(f"  涉及台风数: {df['typhoon_id'].nunique()}")
    
    print(f"\n📈 平均绝对误差 (MAE):")
    print(f"  纬度: {df['error_lat'].abs().mean():.4f}°")
    print(f"  经度: {df['error_lon'].abs().mean():.4f}°")
    print(f"  风速: {df['error_wind'].abs().mean():.2f} kt")
    print(f"  气压: {df['error_pres'].abs().mean():.2f} hPa")
    
    print(f"\n📊 均方根误差 (RMSE):")
    print(f"  纬度: {(df['error_lat']**2).mean()**0.5:.4f}°")
    print(f"  经度: {(df['error_lon']**2).mean()**0.5:.4f}°")
    print(f"  风速: {(df['error_wind']**2).mean()**0.5:.2f} kt")
    print(f"  气压: {(df['error_pres']**2).mean()**0.5:.2f} hPa")
    
    print(f"\n🎯 预测值范围:")
    print(f"  纬度: {df['pred_lat'].min():.2f}° ~ {df['pred_lat'].max():.2f}°")
    print(f"  经度: {df['pred_lon'].min():.2f}° ~ {df['pred_lon'].max():.2f}°")
    print(f"  风速: {df['pred_wind'].min():.1f} ~ {df['pred_wind'].max():.1f} kt")
    print(f"  气压: {df['pred_pres'].min():.1f} ~ {df['pred_pres'].max():.1f} hPa")
    
    # 按强度分类统计
    def classify_typhoon(wind):
        if wind >= 105:
            return "超强台风"
        elif wind >= 85:
            return "强台风"
        elif wind >= 64:
            return "台风"
        elif wind >= 48:
            return "强热带风暴"
        elif wind >= 34:
            return "热带风暴"
        else:
            return "热带低压"
    
    df['intensity'] = df['true_wind'].apply(classify_typhoon)
    print(f"\n🌪️ 按强度分类统计:")
    for intensity in df['intensity'].unique():
        subset = df[df['intensity'] == intensity]
        print(f"\n  {intensity} ({len(subset)} 个样本):")
        print(f"    风速MAE: {subset['error_wind'].abs().mean():.2f} kt")
        print(f"    气压MAE: {subset['error_pres'].abs().mean():.2f} hPa")


def query_from_db():
    """从数据库查询结果"""
    print("\n" + "=" * 60)
    print("数据库查询结果")
    print("=" * 60)
    
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM prediction_results")
        count = cursor.fetchone()[0]
        print(f"总记录数: {count}")
        
        if count > 0:
            # 总体统计
            cursor.execute("""
                SELECT 
                    AVG(abs_error_lat) as mae_lat,
                    AVG(abs_error_lon) as mae_lon,
                    AVG(abs_error_wind) as mae_wind,
                    AVG(abs_error_pres) as mae_pres,
                    MIN(pred_lat) as min_lat,
                    MAX(pred_lat) as max_lat,
                    MIN(pred_lon) as min_lon,
                    MAX(pred_lon) as max_lon
                FROM prediction_results
            """)
            stats = cursor.fetchone()
            print(f"\n📊 数据库统计:")
            print(f"  MAE纬度: {stats[0]:.4f}°")
            print(f"  MAE经度: {stats[1]:.4f}°")
            print(f"  MAE风速: {stats[2]:.2f} kt")
            print(f"  MAE气压: {stats[3]:.2f} hPa")
            print(f"  纬度范围: {stats[4]:.2f}° ~ {stats[5]:.2f}°")
            print(f"  经度范围: {stats[6]:.2f}° ~ {stats[7]:.2f}°")
            
            # 最新5条记录
            cursor.execute("""
                SELECT typhoon_id, pred_lat, pred_lon, pred_wind, pred_pres,
                       true_lat, true_lon, true_wind, true_pres
                FROM prediction_results 
                ORDER BY id DESC LIMIT 5
            """)
            rows = cursor.fetchall()
            print(f"\n📝 最新5条预测记录:")
            for row in rows:
                print(f"\n  台风 {row[0]}:")
                print(f"    预测: 纬度={row[1]:.2f}°, 经度={row[2]:.2f}°, 风速={row[3]:.1f}kt, 气压={row[4]:.1f}hPa")
                print(f"    真实: 纬度={row[5]:.2f}°, 经度={row[6]:.2f}°, 风速={row[7]:.1f}kt, 气压={row[8]:.1f}hPa")


if __name__ == "__main__":
    print("=" * 60)
    print("LSTM 预测结果保存工具 v2.0")
    print("=" * 60)
    
    # 1. 显示详细统计
    show_detailed_stats()
    
    # 2. 保存到数据库
    success = save_to_database()
    
    if success:
        # 3. 从数据库查询验证
        query_from_db()
        print("\n" + "=" * 60)
        print("✅ 所有操作完成！")
        print("=" * 60)
    else:
        print("\n❌ 保存失败")