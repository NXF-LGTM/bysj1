#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Django管理命令：导入台风数据集
将CSV文件导入到dataset表中，匹配LSTM算法所需的数据格式
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from typing import Dict, List, Tuple, Optional
import os
import csv
import glob
import pandas as pd
import numpy as np


class Command(BaseCommand):
    help = "从CSV文件导入台风数据到dataset表（匹配LSTM算法格式）"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="导入前先清空表数据",
        )
        parser.add_argument(
            "--file",
            type=str,
            default=None,
            help="指定CSV文件路径（默认：自动查找）",
        )
        parser.add_argument(
            "--directory",
            type=str,
            default="dataset/data/processed",
            help="CSV文件所在目录 (默认: dataset/data/processed)",
        )
        parser.add_argument(
            "--skip-if-exists",
            action="store_true",
            help="如果表中已有数据则跳过导入",
        )
        parser.add_argument(
            "--normalize-lon",
            action="store_true",
            help="将经度从0-360转换为-180-180",
        )

    def handle(self, *args, **options):
        """执行导入命令"""
        self.stdout.write(self.style.SUCCESS("=" * 60))
        self.stdout.write(self.style.SUCCESS("台风数据导入工具"))
        self.stdout.write(self.style.SUCCESS("=" * 60))

        try:
            # 检查是否需要跳过导入
            if options["skip_if_exists"]:
                from dataset.models import Dataset

                try:
                    data_count = Dataset.objects.count()
                    if data_count > 0:
                        self.stdout.write(
                            self.style.WARNING(
                                f"⚠ dataset表已存在数据（{data_count} 条记录），跳过导入"
                            )
                        )
                        self.stdout.write("提示：使用 --clear 参数可清空现有数据后重新导入")
                        return
                    else:
                        self.stdout.write("✓ dataset表为空，继续执行导入...")
                except Exception as e:
                    self.stdout.write(f"dataset表不存在，将创建新表: {e}")

            # 清空表数据（如果指定）
            if options["clear"]:
                self.stdout.write("清空现有数据...")
                result = self.clear_dataset_table()
                if result["success"]:
                    self.stdout.write(self.style.SUCCESS(result["message"]))
                else:
                    self.stdout.write(self.style.ERROR(result["message"]))
                    return

            # 执行导入
            with transaction.atomic():
                result = self.import_csv_to_db(
                    directory=options["directory"],
                    csv_file=options["file"],
                    normalize_lon=options["normalize_lon"]
                )

            if result["success"]:
                self.stdout.write("\n" + "=" * 60)
                self.stdout.write(self.style.SUCCESS("✓ 数据导入成功！"))
                self.stdout.write(f"  CSV文件: {result.get('csv_file', 'N/A')}")
                self.stdout.write(f"  导入记录数: {result.get('imported_count', 0)}")
                self.stdout.write(f"  台风数量: {result.get('typhoon_count', 0)}")
                self.stdout.write(f"  时间范围: {result.get('date_range', 'N/A')}")
                
                # 输出字段映射信息
                self.stdout.write(f"\n字段映射:")
                for db_field, csv_field in result.get('field_mappings', {}).items():
                    self.stdout.write(f"  {db_field} <- {csv_field}")
                self.stdout.write("=" * 60)
            else:
                self.stdout.write(self.style.ERROR(f"✗ 导入失败：{result['message']}"))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"✗ 执行导入时出错: {e}"))
            import traceback
            traceback.print_exc()

    def get_field_mappings(self) -> Dict[str, Dict[str, str]]:
        """
        获取CSV字段到数据库字段的映射
        匹配LSTM算法所需的数据字段
        """
        mappings = {
            # 基本信息
            'SID': {'csv_field': 'SID', 'type': 'string', 'required': True},
            'NAME': {'csv_field': 'NAME', 'type': 'string', 'required': False},
            'ISO_TIME': {'csv_field': 'ISO_TIME', 'type': 'datetime', 'required': True},
            
            # 位置信息（LSTM输入特征）
            'LAT': {'csv_field': 'LAT', 'type': 'float', 'required': True},
            'LON': {'csv_field': 'LON', 'type': 'float', 'required': True},
            
            # 强度信息（LSTM输入特征+标签）
            'WMO_WIND': {'csv_field': 'WMO_WIND', 'type': 'float', 'required': True},
            'WMO_PRES': {'csv_field': 'WMO_PRES', 'type': 'float', 'required': True},
            
            # 环境特征（LSTM输入特征）
            'DIST2LAND': {'csv_field': 'DIST2LAND', 'type': 'float', 'required': False},
            'STORM_SPEED': {'csv_field': 'STORM_SPEED', 'type': 'float', 'required': False},
            'STORM_DIR': {'csv_field': 'STORM_DIR', 'type': 'float', 'required': False},
            
            # 分类信息
            'INTENSITY_CLASS': {'csv_field': 'INTENSITY_CLASS', 'type': 'string', 'required': False},
        }
        return mappings

    def normalize_longitude(self, lon_value) -> float:
        """将经度从0-360转换为-180-180"""
        try:
            lon = float(lon_value)
            if lon > 180:
                return lon - 360
            return lon
        except (ValueError, TypeError):
            return lon_value

    def safe_cast(self, value: Optional[str], data_type: str) -> Optional[object]:
        """基于数据类型做安全转换"""
        if value is None or value == '' or value == 'null':
            return None
        
        value = str(value).strip()
        if value == '':
            return None
        
        dt = (data_type or "string").lower()
        try:
            if dt in ("int", "integer"):
                return int(float(value))
            if dt in ("float", "double"):
                return float(value)
            if dt in ("datetime", "timestamp"):
                # 尝试解析多种日期格式
                for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%d', '%Y/%m/%d %H:%M:%S']:
                    try:
                        from datetime import datetime
                        return datetime.strptime(value, fmt)
                    except ValueError:
                        continue
                return value
            return value
        except Exception:
            return None

    def find_csv_file(self, directory: str, specific_file: str = None) -> Optional[str]:
        """查找CSV文件"""
        if specific_file and os.path.exists(specific_file):
            return specific_file
        
        if specific_file:
            # 尝试在目录中查找指定文件名
            full_path = os.path.join(directory, specific_file)
            if os.path.exists(full_path):
                return full_path
        
        if not os.path.exists(directory):
            # 尝试多个可能的路径（重构后的新路径优先）
            # 文件位置: backend/apps/modules/dataset/management/commands/import_dataset.py
            _SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
            _APPS_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(_SCRIPT_DIR))))   # backend/apps
            _BACKEND_ROOT = os.path.dirname(_APPS_ROOT)                                             # backend
            possible_paths = [
                os.path.join(_BACKEND_ROOT, "storage", "datasets", "raw", "processed"),
                os.path.join(_BACKEND_ROOT, "ml", "training", "dataset", "data", "processed"),
                directory,
                f"c:/Users/Administrator/Desktop/BYSJ/algorithm/{directory}",
                f"c:/Users/Administrator/Desktop/BYSJ/{directory}",
                "dataset/data/processed",
                "algorithm/dataset/data/processed",
            ]
            for path in possible_paths:
                if os.path.exists(path):
                    directory = path
                    break
            else:
                raise FileNotFoundError(f"目录不存在: {directory}")
        
        # 搜索CSV文件
        csv_pattern = os.path.join(directory, "*.csv")
        csv_files = glob.glob(csv_pattern)
        
        # 优先查找 data.csv
        data_csv = os.path.join(directory, "data.csv")
        if data_csv in csv_files:
            return data_csv
        
        # 其次查找 train.csv
        train_csv = os.path.join(directory, "train.csv")
        if train_csv in csv_files:
            return train_csv
        
        return csv_files[0] if csv_files else None

    def read_and_validate_csv(self, csv_file_path: str, normalize_lon: bool = False) -> Tuple[List[Dict], Dict]:
        """读取并验证CSV文件"""
        self.stdout.write(f"正在读取CSV文件: {csv_file_path}")
        
        try:
            # 使用pandas读取以获得更好的数据处理能力
            df = pd.read_csv(csv_file_path, encoding='utf-8-sig')
            self.stdout.write(f"原始数据形状: {df.shape}")
            self.stdout.write(f"列名: {df.columns.tolist()}")
            
            # 经度转换
            if normalize_lon and 'LON' in df.columns:
                df['LON'] = df['LON'].apply(self.normalize_longitude)
                self.stdout.write("✓ 经度已转换（0-360° → -180-180°）")
            
            # 检查必需字段
            mappings = self.get_field_mappings()
            required_fields = [info['csv_field'] for info in mappings.values() if info.get('required', False)]
            
            missing_fields = [f for f in required_fields if f not in df.columns]
            if missing_fields:
                raise ValueError(f"CSV文件缺少必需字段: {missing_fields}")
            
            # 处理缺失值
            self.stdout.write("处理缺失值...")
            for col in df.columns:
                if df[col].isna().sum() > 0:
                    # 使用前向填充后向填充
                    df[col] = df[col].ffill().bfill().fillna(0)
                    self.stdout.write(f"  {col}: 填充 {df[col].isna().sum()} 个缺失值")
            
            # 转换为字典列表
            rows = df.to_dict('records')
            
            # 统计信息
            stats = {
                'total_rows': len(rows),
                'typhoon_count': df['SID'].nunique() if 'SID' in df.columns else 0,
                'date_range': f"{df['ISO_TIME'].min()} 至 {df['ISO_TIME'].max()}" if 'ISO_TIME' in df.columns else 'N/A',
                'columns': df.columns.tolist()
            }
            
            return rows, stats
            
        except Exception as e:
            raise Exception(f"读取CSV文件失败: {e}")

    def import_data_to_db(self, data_rows: List[Dict], normalize_lon: bool = False) -> Dict:
        """将数据导入到数据库"""
        if not data_rows:
            return {'success': False, 'message': '没有数据需要导入'}
        
        try:
            from dataset.models import Dataset
            
            mappings = self.get_field_mappings()
            successful_imports = 0
            failed_imports = 0
            field_mappings_used = {}
            
            self.stdout.write(f"开始导入数据，共 {len(data_rows)} 条记录...")
            
            # 批量导入以提高性能
            batch_size = 1000
            instances = []
            
            for row_index, row in enumerate(data_rows):
                try:
                    model_data = {}
                    
                    # 根据映射构建模型数据
                    for db_field, mapping in mappings.items():
                        csv_field = mapping['csv_field']
                        data_type = mapping['type']
                        
                        # 获取原始值
                        raw_value = row.get(csv_field)
                        
                        # 特殊处理经度
                        if db_field == 'LON' and normalize_lon and raw_value is not None:
                            raw_value = self.normalize_longitude(raw_value)
                        
                        # 类型转换
                        processed_value = self.safe_cast(raw_value, data_type)
                        model_data[db_field] = processed_value
                        field_mappings_used[db_field] = csv_field
                    
                    # 创建实例
                    instance = Dataset(**model_data)
                    instances.append(instance)
                    successful_imports += 1
                    
                    # 批量保存
                    if len(instances) >= batch_size:
                        Dataset.objects.bulk_create(instances, ignore_conflicts=True)
                        self.stdout.write(f"  已导入 {successful_imports} 条记录...")
                        instances = []
                    
                except Exception as e:
                    failed_imports += 1
                    if failed_imports <= 10:  # 只显示前10个错误
                        self.stdout.write(self.style.WARNING(f"  第 {row_index + 1} 行导入失败: {e}"))
                    continue
            
            # 保存剩余的记录
            if instances:
                Dataset.objects.bulk_create(instances, ignore_conflicts=True)
            
            self.stdout.write(f"\n导入完成: 成功 {successful_imports} 条，失败 {failed_imports} 条")
            
            return {
                'success': True,
                'imported_count': successful_imports,
                'failed_count': failed_imports,
                'field_mappings': field_mappings_used
            }
            
        except Exception as e:
            raise Exception(f"数据导入失败: {e}")

    def import_csv_to_db(self, directory: str, csv_file: str = None, normalize_lon: bool = False) -> Dict:
        """主方法：导入CSV文件到数据库"""
        try:
            # 1. 查找CSV文件
            self.stdout.write(f"正在搜索目录: {directory}")
            csv_path = self.find_csv_file(directory, csv_file)
            
            if not csv_path:
                return {
                    "success": False,
                    "message": f"在目录 {directory} 中未找到CSV文件"
                }
            
            self.stdout.write(f"✓ 找到CSV文件: {csv_path}")
            
            # 2. 读取并验证CSV数据
            rows, stats = self.read_and_validate_csv(csv_path, normalize_lon)
            self.stdout.write(f"✓ 读取到 {stats['total_rows']} 行数据")
            self.stdout.write(f"✓ 台风数量: {stats['typhoon_count']}")
            self.stdout.write(f"✓ 时间范围: {stats['date_range']}")
            
            # 3. 导入到数据库
            self.stdout.write("\n正在导入数据到数据库...")
            result = self.import_data_to_db(rows, normalize_lon)
            
            if result['success']:
                result.update({
                    'csv_file': csv_path,
                    'typhoon_count': stats['typhoon_count'],
                    'date_range': stats['date_range']
                })
            
            return result
            
        except Exception as e:
            return {"success": False, "message": f"导入失败: {str(e)}"}

    def clear_dataset_table(self) -> Dict:
        """清空dataset表中的所有数据"""
        try:
            from dataset.models import Dataset
            
            deleted_count, _ = Dataset.objects.all().delete()
            
            return {
                "success": True,
                "message": f"成功清空dataset表，删除了 {deleted_count} 条记录"
            }
        except Exception as e:
            return {"success": False, "message": f"清空数据表失败: {str(e)}"}