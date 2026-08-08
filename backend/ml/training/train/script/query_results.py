#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""查询预测结果 - 增强版"""

import os
import sys
import django

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TRAINING_ROOT = os.path.dirname(os.path.dirname(_SCRIPT_DIR))
BACKEND_ROOT = os.path.dirname(os.path.dirname(TRAINING_ROOT))
_PROJECT_ROOT = BACKEND_ROOT
sys.path.append(os.path.join(BACKEND_ROOT, 'apps'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.db import connection


def query_results():
    """查询预测结果"""
    
    with connection.cursor() as cursor:
        # 1. 总记录数
        cursor.execute("SELECT COUNT(*) FROM prediction_results")
        count = cursor.fetchone()[0]
        print(f"\n{'='*60}")
        print(f"📊 预测结果统计")
        print(f"{'='*60}")
        print(f"总预测记录数: {count}")
        
        if count == 0:
            print("暂无数据")
            return
        
        # 2. 平均误差
        cursor.execute("""
            SELECT 
                AVG(error_lat) as avg_lat,
                AVG(error_lon) as avg_lon,
                AVG(error_wind) as avg_wind,
                AVG(error_pres) as avg_pres,
                AVG(abs_error_lat) as mae_lat,
                AVG(abs_error_lon) as mae_lon,
                AVG(abs_error_wind) as mae_wind,
                AVG(abs_error_pres) as mae_pres
            FROM prediction_results
        """)
        stats = cursor.fetchone()
        
        print(f"\n📈 平均误差 (有正负):")
        print(f"  纬度误差: {stats[0]:+.4f}°")
        print(f"  经度误差: {stats[1]:+.4f}°")
        print(f"  风速误差: {stats[2]:+.2f} kt")
        print(f"  气压误差: {stats[3]:+.2f} hPa")
        
        print(f"\n📈 平均绝对误差 (MAE):")
        print(f"  纬度: {stats[4]:.4f}°")
        print(f"  经度: {stats[5]:.4f}°")
        print(f"  风速: {stats[6]:.2f} kt")
        print(f"  气压: {stats[7]:.2f} hPa")
        
        # 3. 误差范围
        cursor.execute("""
            SELECT 
                MIN(error_lat), MAX(error_lat),
                MIN(error_lon), MAX(error_lon),
                MIN(error_wind), MAX(error_wind),
                MIN(error_pres), MAX(error_pres)
            FROM prediction_results
        """)
        ranges = cursor.fetchone()
        
        print(f"\n📊 误差范围:")
        print(f"  纬度: {ranges[0]:.4f}° ~ {ranges[1]:.4f}°")
        print(f"  经度: {ranges[2]:.4f}° ~ {ranges[3]:.4f}°")
        print(f"  风速: {ranges[4]:.2f} ~ {ranges[5]:.2f} kt")
        print(f"  气压: {ranges[6]:.2f} ~ {ranges[7]:.2f} hPa")
        
        # 4. 预测值范围
        cursor.execute("""
            SELECT 
                MIN(pred_lat), MAX(pred_lat),
                MIN(pred_lon), MAX(pred_lon),
                MIN(pred_wind), MAX(pred_wind),
                MIN(pred_pres), MAX(pred_pres)
            FROM prediction_results
        """)
        pred_ranges = cursor.fetchone()
        
        print(f"\n🎯 预测值范围:")
        print(f"  纬度: {pred_ranges[0]:.2f}° ~ {pred_ranges[1]:.2f}°")
        print(f"  经度: {pred_ranges[2]:.2f}° ~ {pred_ranges[3]:.2f}°")
        print(f"  风速: {pred_ranges[4]:.1f} ~ {pred_ranges[5]:.1f} kt")
        print(f"  气压: {pred_ranges[6]:.1f} ~ {pred_ranges[7]:.1f} hPa")
        
        # 5. 前10条记录
        cursor.execute("""
            SELECT typhoon_id, 
                   pred_lat, pred_lon, pred_wind, pred_pres,
                   true_lat, true_lon, true_wind, true_pres,
                   error_lat, error_lon, error_wind, error_pres
            FROM prediction_results 
            ORDER BY id DESC
            LIMIT 10
        """)
        rows = cursor.fetchall()
        
        print(f"\n📝 最新10条预测结果:")
        print(f"{'-'*80}")
        for row in rows:
            print(f"\n  台风 ID: {row[0]}")
            print(f"    预测: 纬度={row[1]:.2f}°, 经度={row[2]:.2f}°, 风速={row[3]:.1f}kt, 气压={row[4]:.1f}hPa")
            print(f"    真实: 纬度={row[5]:.2f}°, 经度={row[6]:.2f}°, 风速={row[7]:.1f}kt, 气压={row[8]:.1f}hPa")
            print(f"    误差: 纬度={row[9]:+.2f}°, 经度={row[10]:+.2f}°, 风速={row[11]:+.1f}kt, 气压={row[12]:+.1f}hPa")
        
        # 6. 按台风统计
        cursor.execute("""
            SELECT 
                typhoon_id,
                COUNT(*) as sample_count,
                AVG(abs_error_lat) as mae_lat,
                AVG(abs_error_lon) as mae_lon,
                AVG(abs_error_wind) as mae_wind,
                AVG(abs_error_pres) as mae_pres
            FROM prediction_results
            GROUP BY typhoon_id
            ORDER BY sample_count DESC
            LIMIT 10
        """)
        typhoon_stats = cursor.fetchall()
        
        print(f"\n🌪️ 各台风预测表现 (Top 10):")
        print(f"{'-'*80}")
        for stat in typhoon_stats:
            print(f"  台风 {stat[0]}: {stat[1]}个样本, MAE(纬度={stat[2]:.3f}°, 经度={stat[3]:.3f}°, 风速={stat[4]:.1f}kt, 气压={stat[5]:.1f}hPa)")
        
        # 7. 按强度分类统计（如果有强度字段）
        try:
            cursor.execute("""
                SELECT 
                    CASE 
                        WHEN true_wind >= 105 THEN '超强台风'
                        WHEN true_wind >= 85 THEN '强台风'
                        WHEN true_wind >= 64 THEN '台风'
                        WHEN true_wind >= 48 THEN '强热带风暴'
                        WHEN true_wind >= 34 THEN '热带风暴'
                        ELSE '热带低压'
                    END as intensity,
                    COUNT(*) as count,
                    AVG(abs_error_wind) as mae_wind,
                    AVG(abs_error_pres) as mae_pres
                FROM prediction_results
                GROUP BY intensity
                ORDER BY mae_wind DESC
            """)
            intensity_stats = cursor.fetchall()
            
            print(f"\n💨 按强度分类统计:")
            print(f"{'-'*80}")
            for stat in intensity_stats:
                print(f"  {stat[0]}: {stat[1]}个样本, MAE(风速={stat[2]:.1f}kt, 气压={stat[3]:.1f}hPa)")
        except:
            pass


def check_table_schema():
    """检查表结构"""
    with connection.cursor() as cursor:
        cursor.execute("PRAGMA table_info(prediction_results)")
        columns = cursor.fetchall()
        print(f"\n📋 表结构:")
        for col in columns:
            print(f"  {col[1]}: {col[2]}")


if __name__ == "__main__":
    query_results()
    print(f"\n{'='*60}")