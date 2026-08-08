import pandas as pd
import os
import sys
import django
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))  # backend/apps/scripts
APPS_ROOT = os.path.dirname(SCRIPT_DIR)                  # backend/apps
BACKEND_ROOT = os.path.dirname(APPS_ROOT)                # backend
sys.path.insert(0, APPS_ROOT)                            # Django 能找到 core, modules
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from modules.dataset.models import Dataset

csv_path = os.path.join(BACKEND_ROOT, 'storage', 'datasets', 'raw', 'processed', 'data.csv')
print(f'读取: {csv_path}')
df = pd.read_csv(csv_path)
print(f'总记录数: {len(df)}')

# 清空现有数据
Dataset.objects.all().delete()
print('已清空现有数据')

# 批量导入
instances = []
batch_size = 1000

for i, row in df.iterrows():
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
        LON=float(row['LON']) if pd.notna(row.get('LON')) else None,
        WMO_WIND=float(row['WMO_WIND']) if pd.notna(row.get('WMO_WIND')) else None,
        WMO_PRES=float(row['WMO_PRES']) if pd.notna(row.get('WMO_PRES')) else None,
        DIST2LAND=float(row['DIST2LAND']) if pd.notna(row.get('DIST2LAND')) else None,
        STORM_SPEED=float(row['STORM_SPEED']) if pd.notna(row.get('STORM_SPEED')) else None,
        STORM_DIR=float(row['STORM_DIR']) if pd.notna(row.get('STORM_DIR')) else None,
        INTENSITY_CLASS=str(row['INTENSITY_CLASS'])[:255] if pd.notna(row.get('INTENSITY_CLASS')) else None,
    )
    instances.append(instance)
    
    if len(instances) >= batch_size:
        Dataset.objects.bulk_create(instances)
        print(f'已导入 {i+1} 条记录...')
        instances = []

if instances:
    Dataset.objects.bulk_create(instances)

print(f'\n✅ 导入完成！')
print(f'总记录数: {Dataset.objects.count()}')
print(f'台风数量: {Dataset.objects.values("SID").distinct().count()}')