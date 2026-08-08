#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""导入完整的台风数据（28,200条）"""

import os
import sys
import django
import pandas as pd
from datetime import datetime
from django.db import models  # 在文件开头添加这行
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))  # backend/apps/scripts
APPS_ROOT = os.path.dirname(SCRIPT_DIR)                  # backend/apps
BACKEND_ROOT = os.path.dirname(APPS_ROOT)                # backend
sys.path.insert(0, APPS_ROOT)                            # Django 能找到 core, modules
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from modules.dataset.models import Dataset

# CSV文件路径
csv_path = os.path.join(BACKEND_ROOT, 'storage', 'datasets', 'raw', 'processed', 'data.csv')

print("=" * 60)
print("导入完整台风数据")
print("=" * 60)

# 读取数据
print(f"\n读取文件: {csv_path}")
df = pd.read_csv(csv_path)
print(f"总记录数: {len(df)}")
print(f"台风数量: {df['SID'].nunique()}")
print(f"时间范围: {df['ISO_TIME'].min()} 至 {df['ISO_TIME'].max()}")

# 清空现有数据
current_count = Dataset.objects.count()
if current_count > 0:
    print(f"\n清空现有 {current_count} 条记录...")
    Dataset.objects.all().delete()

# 批量导入
print("\n开始导入数据...")
instances = []
batch_size = 1000
success_count = 0

for i, row in df.iterrows():
    # 处理经度
    lon = row.get('LON')
    if pd.notna(lon) and lon > 180:
        lon = lon - 360
    
    # 处理时间
    iso_time = None
    if pd.notna(row.get('ISO_TIME')):
        try:
            iso_time = datetime.strptime(str(row['ISO_TIME']), '%Y-%m-%d %H:%M:%S')
        except:
            iso_time = row.get('ISO_TIME')
    
    instance = Dataset(
        SID=str(row['SID'])[:255] if pd.notna(row.get('SID')) else None,
        NAME=str(row['NAME'])[:255] if pd.notna(row.get('NAME')) else None,
        ISO_TIME=iso_time,
        LAT=float(row['LAT']) if pd.notna(row.get('LAT')) else None,
        LON=float(lon) if lon is not None else None,
        WMO_WIND=float(row['WMO_WIND']) if pd.notna(row.get('WMO_WIND')) else None,
        WMO_PRES=float(row['WMO_PRES']) if pd.notna(row.get('WMO_PRES')) else None,
        DIST2LAND=float(row['DIST2LAND']) if pd.notna(row.get('DIST2LAND')) else None,
        STORM_SPEED=float(row['STORM_SPEED']) if pd.notna(row.get('STORM_SPEED')) else None,
        STORM_DIR=float(row['STORM_DIR']) if pd.notna(row.get('STORM_DIR')) else None,
        INTENSITY_CLASS=str(row['INTENSITY_CLASS'])[:255] if pd.notna(row.get('INTENSITY_CLASS')) else None,
    )
    instances.append(instance)
    success_count += 1
    
    if len(instances) >= batch_size:
        Dataset.objects.bulk_create(instances)
        print(f"已导入 {success_count} 条记录...")
        instances = []

# 保存剩余记录
if instances:
    Dataset.objects.bulk_create(instances)

print(f"\n✅ 导入完成！")
print(f"总记录数: {Dataset.objects.count()}")
print(f"台风数量: {Dataset.objects.values('SID').distinct().count()}")

# 显示统计
print(f"\n数据统计:")
print(f"  纬度范围: {Dataset.objects.aggregate(models.Min('LAT'), models.Max('LAT'))}")
print(f"  经度范围: {Dataset.objects.aggregate(models.Min('LON'), models.Max('LON'))}")
print(f"  风速范围: {Dataset.objects.aggregate(models.Min('WMO_WIND'), models.Max('WMO_WIND'))}")