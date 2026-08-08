import pandas as pd
import os
import sys
import django
from datetime import datetime

# 设置Django环境
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))  # backend/apps/scripts
APPS_ROOT = os.path.dirname(SCRIPT_DIR)                  # backend/apps
BACKEND_ROOT = os.path.dirname(APPS_ROOT)                # backend
sys.path.insert(0, APPS_ROOT)                            # Django 能找到 core, modules
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from modules.dataset.models import Dataset

# 读取数据
csv_path = os.path.join(BACKEND_ROOT, 'storage', 'datasets', 'raw', 'processed', 'data.csv')
print(f'读取文件: {csv_path}')
df = pd.read_csv(csv_path)
print(f'总记录数: {len(df)}')
print(f'列名: {df.columns.tolist()}')

# 清空现有数据
count = Dataset.objects.count()
if count > 0:
    print(f'清空现有 {count} 条记录...')
    Dataset.objects.all().delete()

# 批量导入
print('开始导入数据...')
instances = []
batch_size = 1000
success_count = 0

for idx, row in df.iterrows():
    try:
        # 处理日期时间
        iso_time = None
        if pd.notna(row.get('ISO_TIME')):
            time_str = str(row['ISO_TIME'])
            try:
                iso_time = datetime.strptime(time_str, '%Y-%m-%d %H:%M:%S')
            except:
                try:
                    iso_time = datetime.strptime(time_str, '%Y-%m-%d %H:%M')
                except:
                    iso_time = time_str
        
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
        success_count += 1
        
        if len(instances) >= batch_size:
            Dataset.objects.bulk_create(instances)
            print(f'已导入 {success_count} 条记录...')
            instances = []
            
    except Exception as e:
        print(f'错误第 {idx} 行: {e}')
        continue

# 保存剩余记录
if instances:
    Dataset.objects.bulk_create(instances)

print(f'\n✅ 导入完成！')
print(f'总记录数: {Dataset.objects.count()}')
print(f'台风数量: {Dataset.objects.values("SID").distinct().count()}')

# 显示样例数据
print(f'\n样例数据:')
for record in Dataset.objects.order_by('-ISO_TIME')[:5]:
    print(f'  {record.SID} - {record.ISO_TIME} - ({record.LAT}, {record.LON}) - {record.WMO_WIND}kt')
