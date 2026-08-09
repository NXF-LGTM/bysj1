#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动生成的特征配置文件 v3.0
生成时间: 2025-08-28T18:28:27.916404
数据来源: dataset/data/processed/data.csv
数据主题: 笔记本电脑
数据形状: (300, 10)
分析器版本: 3.0
"""

from typing import Dict, List, Any, Optional

# ========== 基础元数据 ==========
DATASET_INFO = {'csv_path': 'dataset/data/processed/data.csv', 'shape': (300, 10), 'columns': ['brand', 'cpu_type', 'ram_size', 'storage_size', 'screen_size', 'battery_life', 'weight', 'has_gpu', 'warranty_years', 'label'], 'theme': 'laptop', 'theme_display_name': '笔记本电脑', 'label_column': 'label', 'generated_at': '2025-08-28T18:28:27.916404', 'analyzer_version': '3.0'}

# ========== 字段信息列表 ==========
FIELDS_INFO = [{'field': 'brand', 'display_name': '品牌', 'data_type': 'categorical', 'widget': 'selectbox', 'min_value': None, 'max_value': None, 'default_value': 'HP', 'step': None, 'options': ['Acer', 'Apple', 'Asus', 'Dell', 'HP', 'LG', 'Lenovo', 'MSI', 'Razer', 'Samsung'], 'sample_values': None}, {'field': 'cpu_type', 'display_name': '处理器', 'data_type': 'categorical', 'widget': 'selectbox', 'min_value': None, 'max_value': None, 'default_value': 'Apple M2', 'step': None, 'options': ['AMD Ryzen 3', 'AMD Ryzen 5', 'AMD Ryzen 7', 'AMD Ryzen 9', 'Apple M1', 'Apple M2', 'Intel i3', 'Intel i5', 'Intel i7', 'Intel i9'], 'sample_values': None}, {'field': 'ram_size', 'display_name': '内存(GB)', 'data_type': 'numeric', 'widget': 'number_input', 'min_value': 4.0, 'max_value': 64.0, 'default_value': 24.946666666666665, 'step': 1, 'options': None, 'sample_values': None}, {'field': 'storage_size', 'display_name': '存储(GB)', 'data_type': 'numeric', 'widget': 'number_input', 'min_value': 128.0, 'max_value': 2048.0, 'default_value': 802.56, 'step': 19, 'options': None, 'sample_values': None}, {'field': 'screen_size', 'display_name': '屏幕尺寸(英寸)', 'data_type': 'numeric', 'widget': 'number_input', 'min_value': 13.3, 'max_value': 17.3, 'default_value': 15.224, 'step': 0.1, 'options': None, 'sample_values': None}, {'field': 'battery_life', 'display_name': '电池续航(小时)', 'data_type': 'numeric', 'widget': 'number_input', 'min_value': 2.0, 'max_value': 15.0, 'default_value': 7.9881597875002806, 'step': 1, 'options': None, 'sample_values': None}, {'field': 'weight', 'display_name': '重量(kg)', 'data_type': 'numeric', 'widget': 'number_input', 'min_value': 0.8, 'max_value': 3.339440404227619, 'default_value': 1.7913440011726092, 'step': 0.1, 'options': None, 'sample_values': None}, {'field': 'has_gpu', 'display_name': '显卡', 'data_type': 'numeric', 'widget': 'number_input', 'min_value': 0.0, 'max_value': 1.0, 'default_value': 0.47333333333333333, 'step': 0.1, 'options': None, 'sample_values': None}, {'field': 'warranty_years', 'display_name': '保修期(年)', 'data_type': 'numeric', 'widget': 'number_input', 'min_value': 1.0, 'max_value': 3.0, 'default_value': 2.01, 'step': 0.1, 'options': None, 'sample_values': None}]

# ========== 完整特征配置 ==========
FEATURE_CONFIG = {'metadata': {'csv_path': 'dataset/data/processed/data.csv', 'shape': (300, 10), 'columns': ['brand', 'cpu_type', 'ram_size', 'storage_size', 'screen_size', 'battery_life', 'weight', 'has_gpu', 'warranty_years', 'label'], 'theme': 'laptop', 'theme_display_name': '笔记本电脑', 'label_column': 'label', 'generated_at': '2025-08-28T18:28:27.916404', 'analyzer_version': '3.0'}, 'features': {'brand': {'column_name': 'brand', 'dtype': 'object', 'type': 'categorical', 'null_count': 0, 'null_percentage': 0.0, 'unique_count': 10, 'options': ['Acer', 'Apple', 'Asus', 'Dell', 'HP', 'LG', 'Lenovo', 'MSI', 'Razer', 'Samsung'], 'default_value': 'HP'}, 'cpu_type': {'column_name': 'cpu_type', 'dtype': 'object', 'type': 'categorical', 'null_count': 0, 'null_percentage': 0.0, 'unique_count': 10, 'options': ['AMD Ryzen 3', 'AMD Ryzen 5', 'AMD Ryzen 7', 'AMD Ryzen 9', 'Apple M1', 'Apple M2', 'Intel i3', 'Intel i5', 'Intel i7', 'Intel i9'], 'default_value': 'Apple M2'}, 'ram_size': {'column_name': 'ram_size', 'dtype': 'int64', 'type': 'numeric', 'null_count': 0, 'null_percentage': 0.0, 'unique_count': 5, 'min_value': 4.0, 'max_value': 64.0, 'mean_value': 24.946666666666665, 'std_value': 21.492407204569844, 'default_value': 24.946666666666665}, 'storage_size': {'column_name': 'storage_size', 'dtype': 'int64', 'type': 'numeric', 'null_count': 0, 'null_percentage': 0.0, 'unique_count': 5, 'min_value': 128.0, 'max_value': 2048.0, 'mean_value': 802.56, 'std_value': 671.3450032917622, 'default_value': 802.56}, 'screen_size': {'column_name': 'screen_size', 'dtype': 'float64', 'type': 'numeric', 'null_count': 0, 'null_percentage': 0.0, 'unique_count': 5, 'min_value': 13.3, 'max_value': 17.3, 'mean_value': 15.224, 'std_value': 1.4531101462001998, 'default_value': 15.224}, 'battery_life': {'column_name': 'battery_life', 'dtype': 'float64', 'type': 'numeric', 'null_count': 0, 'null_percentage': 0.0, 'unique_count': 300, 'min_value': 2.0, 'max_value': 15.0, 'mean_value': 7.9881597875002806, 'std_value': 1.9544029556523563, 'default_value': 7.9881597875002806}, 'weight': {'column_name': 'weight', 'dtype': 'float64', 'type': 'numeric', 'null_count': 0, 'null_percentage': 0.0, 'unique_count': 294, 'min_value': 0.8, 'max_value': 3.339440404227619, 'mean_value': 1.7913440011726092, 'std_value': 0.4761379050323679, 'default_value': 1.7913440011726092}, 'has_gpu': {'column_name': 'has_gpu', 'dtype': 'bool', 'type': 'numeric', 'null_count': 0, 'null_percentage': 0.0, 'unique_count': 2, 'min_value': 0.0, 'max_value': 1.0, 'mean_value': 0.47333333333333333, 'std_value': 0.5001226159575232, 'default_value': 0.47333333333333333}, 'warranty_years': {'column_name': 'warranty_years', 'dtype': 'int64', 'type': 'numeric', 'null_count': 0, 'null_percentage': 0.0, 'unique_count': 3, 'min_value': 1.0, 'max_value': 3.0, 'mean_value': 2.01, 'std_value': 0.8075107297090967, 'default_value': 2.01}}, 'ui_mapping': {'brand': {'label': '品牌', 'widget': 'selectbox', 'options': ['Acer', 'Apple', 'Asus', 'Dell', 'HP', 'LG', 'Lenovo', 'MSI', 'Razer', 'Samsung'], 'index': 0}, 'cpu_type': {'label': '处理器', 'widget': 'selectbox', 'options': ['AMD Ryzen 3', 'AMD Ryzen 5', 'AMD Ryzen 7', 'AMD Ryzen 9', 'Apple M1', 'Apple M2', 'Intel i3', 'Intel i5', 'Intel i7', 'Intel i9'], 'index': 0}, 'ram_size': {'label': '内存(GB)', 'widget': 'number_input', 'min_value': 4.0, 'max_value': 64.0, 'value': 24.946666666666665, 'step': 1}, 'storage_size': {'label': '存储(GB)', 'widget': 'number_input', 'min_value': 128.0, 'max_value': 2048.0, 'value': 802.56, 'step': 19}, 'screen_size': {'label': '屏幕尺寸(英寸)', 'widget': 'number_input', 'min_value': 13.3, 'max_value': 17.3, 'value': 15.224, 'step': 0.1}, 'battery_life': {'label': '电池续航(小时)', 'widget': 'number_input', 'min_value': 2.0, 'max_value': 15.0, 'value': 7.9881597875002806, 'step': 1}, 'weight': {'label': '重量(kg)', 'widget': 'number_input', 'min_value': 0.8, 'max_value': 3.339440404227619, 'value': 1.7913440011726092, 'step': 0.1}, 'has_gpu': {'label': '显卡', 'widget': 'number_input', 'min_value': 0.0, 'max_value': 1.0, 'value': 0.47333333333333333, 'step': 0.1}, 'warranty_years': {'label': '保修期(年)', 'widget': 'number_input', 'min_value': 1.0, 'max_value': 3.0, 'value': 2.01, 'step': 0.1}}}

# ========== 便捷访问函数 ==========
def get_field_by_name(field_name: str) -> Optional[Dict[str, Any]]:
    """根据字段名获取字段信息"""
    return next((f for f in FIELDS_INFO if f["field"] == field_name), None)

def get_fields_by_type(data_type: str) -> List[Dict[str, Any]]:
    """根据数据类型获取字段列表"""
    return [f for f in FIELDS_INFO if f["data_type"] == data_type]

def get_numeric_fields() -> List[Dict[str, Any]]:
    """获取所有数值字段"""
    return get_fields_by_type("numeric")

def get_categorical_fields() -> List[Dict[str, Any]]:
    """获取所有分类字段"""
    return [f for f in FIELDS_INFO if f["data_type"] in ["categorical", "categorical_numeric"]]

def get_display_names() -> Dict[str, str]:
    """获取所有字段的显示名称映射"""
    return {f["field"]: f["display_name"] for f in FIELDS_INFO}

def get_field_options(field_name: str) -> List[Any]:
    """获取分类字段的选项"""
    field = get_field_by_name(field_name)
    return field.get("options", []) if field else []

def get_summary() -> Dict[str, Any]:
    """获取数据集摘要信息"""
    type_counts = {}
    for field in FIELDS_INFO:
        dtype = field["data_type"]
        type_counts[dtype] = type_counts.get(dtype, 0) + 1
    
    return {
        "total_features": len(FIELDS_INFO),
        "data_shape": DATASET_INFO["shape"],
        "theme": DATASET_INFO["theme_display_name"],
        "type_distribution": type_counts
    }

# ========== 使用示例 ==========
if __name__ == "__main__":
    summary = get_summary()
    print("数据集摘要:")
    print(f"  主题: {summary['theme']}")
    print(f"  形状: {summary['data_shape']}")
    print(f"  特征数: {summary['total_features']}")
    print(f"  类型分布: {summary['type_distribution']}")
    
    print("\n🔢 数值字段:")
    for field in get_numeric_fields()[:5]:
        print(f"  - {field['display_name']} ({field['field']})")
    
    print("\n分类字段:")
    for field in get_categorical_fields()[:5]:
        options_count = len(field.get('options', []))
        print(f"  - {field['display_name']} ({field['field']}): {options_count} 个选项")
