#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动生成的台风特征配置文件
生成时间: 2026-05-20T21:11:52.754691
数据来源: storage/datasets/raw/processed/train.csv
"""

import numpy as np

# 数据集元数据
DATASET_INFO = {'csv_path': 'storage/datasets/train.csv', 'shape': (19224, 11), 'columns': ['SID', 'NAME', 'ISO_TIME', 'LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR', 'INTENSITY_CLASS'], 'theme': 'typhoon', 'theme_display_name': '台风数据', 'label_columns': ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES'], 'feature_columns': ['SID', 'NAME', 'ISO_TIME', 'DIST2LAND', 'STORM_SPEED', 'STORM_DIR', 'INTENSITY_CLASS'], 'generated_at': '2026-05-20T21:11:52.754691', 'analyzer_version': '1.0'}

# 特征配置
FEATURES_CONFIG = {'SID': {'column_name': 'SID', 'dtype': 'str', 'type': 'text', 'null_count': 0, 'null_percentage': np.float64(0.0), 'unique_count': 791, 'sample': '1957244N15210'}, 'NAME': {'column_name': 'NAME', 'dtype': 'str', 'type': 'text', 'null_count': 0, 'null_percentage': np.float64(0.0), 'unique_count': 426, 'sample': 'DELLA'}, 'ISO_TIME': {'column_name': 'ISO_TIME', 'dtype': 'str', 'type': 'datetime', 'null_count': 0, 'null_percentage': np.float64(0.0), 'unique_count': 15208}, 'LAT': {'column_name': 'LAT', 'dtype': 'float64', 'type': 'datetime', 'null_count': 0, 'null_percentage': np.float64(0.0), 'unique_count': 8943}, 'LON': {'column_name': 'LON', 'dtype': 'float64', 'type': 'datetime', 'null_count': 0, 'null_percentage': np.float64(0.0), 'unique_count': 10618}, 'WMO_WIND': {'column_name': 'WMO_WIND', 'dtype': 'float64', 'type': 'datetime', 'null_count': 0, 'null_percentage': np.float64(0.0), 'unique_count': 29}, 'WMO_PRES': {'column_name': 'WMO_PRES', 'dtype': 'float64', 'type': 'datetime', 'null_count': 0, 'null_percentage': np.float64(0.0), 'unique_count': 79}, 'DIST2LAND': {'column_name': 'DIST2LAND', 'dtype': 'int64', 'type': 'datetime', 'null_count': 0, 'null_percentage': np.float64(0.0), 'unique_count': 2709}, 'STORM_SPEED': {'column_name': 'STORM_SPEED', 'dtype': 'float64', 'type': 'datetime', 'null_count': 0, 'null_percentage': np.float64(0.0), 'unique_count': 61}, 'STORM_DIR': {'column_name': 'STORM_DIR', 'dtype': 'float64', 'type': 'datetime', 'null_count': 0, 'null_percentage': np.float64(0.0), 'unique_count': 351}, 'INTENSITY_CLASS': {'column_name': 'INTENSITY_CLASS', 'dtype': 'str', 'type': 'categorical', 'null_count': 0, 'null_percentage': np.float64(0.0), 'unique_count': 7, 'options': ['热带低压', '热带风暴', '一级台风', '四级台风', '五级超强台风', '三级台风', '二级台风']}}

# UI映射配置
UI_MAPPING = {'SID': {'label': '台风ID', 'widget': 'text_input', 'value': ''}, 'NAME': {'label': '台风名称', 'widget': 'text_input', 'value': ''}, 'ISO_TIME': {'label': '时间', 'widget': 'date_input', 'value': '2026-05-20'}, 'LAT': {'label': '纬度', 'widget': 'date_input', 'value': '2026-05-20'}, 'LON': {'label': '经度', 'widget': 'date_input', 'value': '2026-05-20'}, 'WMO_WIND': {'label': '风速', 'widget': 'date_input', 'value': '2026-05-20'}, 'WMO_PRES': {'label': '气压', 'widget': 'date_input', 'value': '2026-05-20'}, 'DIST2LAND': {'label': '离岸距离', 'widget': 'date_input', 'value': '2026-05-20'}, 'STORM_SPEED': {'label': '移动速度', 'widget': 'date_input', 'value': '2026-05-20'}, 'STORM_DIR': {'label': '移动方向', 'widget': 'date_input', 'value': '2026-05-20'}, 'INTENSITY_CLASS': {'label': '强度等级', 'widget': 'selectbox', 'options': ['热带低压', '热带风暴', '一级台风', '四级台风', '五级超强台风', '三级台风', '二级台风'], 'index': 0}}

# 字段映射
FIELD_MAPPING = {'SID': 'SID', 'NAME': 'NAME', 'ISO_TIME': 'ISO_TIME', 'LAT': 'LAT', 'LON': 'LON', 'WMO_WIND': 'WMO_WIND', 'WMO_PRES': 'WMO_PRES', 'DIST2LAND': 'DIST2LAND', 'STORM_SPEED': 'STORM_SPEED', 'STORM_DIR': 'STORM_DIR', 'INTENSITY_CLASS': 'INTENSITY_CLASS'}

def get_numeric_fields():
    """获取数值字段列表"""
    return [col for col, info in FEATURES_CONFIG.items() if info["type"] == "numeric"]

def get_categorical_fields():
    """获取分类字段列表"""
    return [col for col, info in FEATURES_CONFIG.items() if info["type"] == "categorical"]

def get_field_info(field_name: str):
    """获取字段信息"""
    return FEATURES_CONFIG.get(field_name)

def get_display_name(field_name: str):
    """获取显示名称"""
    return UI_MAPPING.get(field_name, {}).get("label", field_name)
