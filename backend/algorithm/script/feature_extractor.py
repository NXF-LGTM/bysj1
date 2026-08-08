#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
台风数据特征分析工具 v1.0
- 专门用于分析台风数据集的特征
- 自动检测台风相关字段
- 生成台风特征配置
"""

import os
import json
import yaml
import logging
import pandas as pd
import argparse
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from dataclasses import dataclass, asdict
from enum import Enum
import warnings

warnings.filterwarnings("ignore")


# ========== 配置数据类 ==========
@dataclass
class TyphoonFieldConfig:
    """台风字段配置数据类"""
    field: str
    display_name: str
    data_type: str
    widget: str = "number_input"
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    default_value: Any = None
    step: Optional[float] = None
    options: Optional[List[Any]] = None
    unit: Optional[str] = None


@dataclass
class AnalysisMetadata:
    """分析元数据"""
    csv_path: str
    shape: Tuple[int, int]
    columns: List[str]
    theme: str
    theme_display_name: str
    label_columns: List[str]
    feature_columns: List[str]
    generated_at: str
    analyzer_version: str = "1.0"


class DataType(Enum):
    """数据类型枚举"""
    NUMERIC = "numeric"
    CATEGORICAL = "categorical"
    DATETIME = "datetime"
    TEXT = "text"
    EMPTY = "empty"


# ========== 日志配置 ==========
class Logger:
    def __init__(self, name: str = "TyphoonAnalyzer", level: int = logging.INFO):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                "%(asctime)s [%(name)s] %(levelname)s: %(message)s",
                datefmt="%H:%M:%S"
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

    def info(self, msg: str) -> None:
        self.logger.info(msg)
    
    def error(self, msg: str) -> None:
        self.logger.error(msg)
    
    def warning(self, msg: str) -> None:
        self.logger.warning(msg)
    
    def debug(self, msg: str) -> None:
        self.logger.debug(msg)


# ========== 台风主题配置 ==========
TYPHOON_THEME_CONFIG = {
    "typhoon": {
        "display_name": "台风数据",
        "field_mappings": {
            "SID": "台风ID",
            "NAME": "台风名称",
            "ISO_TIME": "时间",
            "LAT": "纬度",
            "LON": "经度",
            "WMO_WIND": "风速",
            "WMO_PRES": "气压",
            "DIST2LAND": "离岸距离",
            "STORM_SPEED": "移动速度",
            "STORM_DIR": "移动方向",
            "INTENSITY_CLASS": "强度等级",
        },
        "default_ranges": {
            "LAT": {"min": 0, "max": 50, "step": 0.1, "unit": "°"},
            "LON": {"min": 100, "max": 180, "step": 0.1, "unit": "°"},
            "WMO_WIND": {"min": 10, "max": 250, "step": 5, "unit": "kt"},
            "WMO_PRES": {"min": 850, "max": 1010, "step": 5, "unit": "hPa"},
            "DIST2LAND": {"min": 0, "max": 2000, "step": 10, "unit": "km"},
            "STORM_SPEED": {"min": 0, "max": 50, "step": 1, "unit": "km/h"},
            "STORM_DIR": {"min": 0, "max": 360, "step": 10, "unit": "°"},
        },
        "intensity_levels": {
            "热带低压": {"wind_min": 0, "wind_max": 33, "color": "blue"},
            "热带风暴": {"wind_min": 34, "wind_max": 47, "color": "green"},
            "强热带风暴": {"wind_min": 48, "wind_max": 63, "color": "yellow"},
            "台风": {"wind_min": 64, "wind_max": 84, "color": "orange"},
            "强台风": {"wind_min": 85, "wind_max": 104, "color": "red"},
            "超强台风": {"wind_min": 105, "wind_max": 250, "color": "purple"},
        },
        "keywords": {
            "typhoon": 3, "台风": 3, "cyclone": 3, "hurricane": 3,
            "wind": 2, "风速": 2, "pressure": 2, "气压": 2,
            "lat": 2, "lon": 2, "latitude": 2, "longitude": 2,
            "sid": 2, "name": 1, "intensity": 2, "强度": 2,
        }
    }
}


# ========== 台风数据检测器 ==========
class TyphoonFieldDetector:
    """台风字段检测器"""
    
    def __init__(self):
        self.logger = Logger("TyphoonFieldDetector")
        self.typhoon_fields = {
            "SID": ["sid", "typhoon_id", "id", "台风id", "台风编号"],
            "NAME": ["name", "typhoon_name", "台风名", "台风名称"],
            "ISO_TIME": ["time", "datetime", "iso_time", "日期", "时间"],
            "LAT": ["lat", "latitude", "纬度"],
            "LON": ["lon", "longitude", "经度"],
            "WMO_WIND": ["wind", "wmo_wind", "风速", "wind_speed"],
            "WMO_PRES": ["pres", "pressure", "wmo_pres", "气压"],
            "DIST2LAND": ["dist2land", "distance", "离岸距离"],
            "STORM_SPEED": ["speed", "storm_speed", "移动速度"],
            "STORM_DIR": ["dir", "direction", "storm_dir", "移动方向"],
            "INTENSITY_CLASS": ["intensity", "class", "强度等级", "类别"],
        }
    
    def detect_field_type(self, column_name: str) -> Optional[str]:
        """检测字段类型"""
        col_lower = column_name.lower()
        
        for field, patterns in self.typhoon_fields.items():
            for pattern in patterns:
                if pattern in col_lower or col_lower == pattern:
                    return field
        
        return None
    
    def classify_fields(self, columns: List[str]) -> Dict[str, str]:
        """分类所有字段"""
        field_mapping = {}
        for col in columns:
            field_type = self.detect_field_type(col)
            if field_type:
                field_mapping[col] = field_type
        
        return field_mapping


# ========== 数据类型检测器 ==========
class DataTypeDetector:
    def __init__(self, categorical_threshold: int = 20):
        self.categorical_threshold = categorical_threshold
        self.logger = Logger("DataTypeDetector")
    
    def detect_column_type(self, series: pd.Series) -> Tuple[DataType, Dict]:
        non_null = series.dropna()
        if len(non_null) == 0:
            return DataType.EMPTY, {}
        
        unique_count = len(non_null.unique())
        
        # 检测日期时间
        if self._is_datetime(non_null):
            return DataType.DATETIME, {}
        
        # 检测数值
        if pd.api.types.is_numeric_dtype(non_null):
            return DataType.NUMERIC, {
                "min": float(non_null.min()),
                "max": float(non_null.max()),
                "mean": float(non_null.mean()),
                "std": float(non_null.std())
            }
        
        # 检测分类
        if unique_count <= self.categorical_threshold:
            return DataType.CATEGORICAL, {
                "options": [str(x) for x in non_null.unique()[:20]]
            }
        
        return DataType.TEXT, {"sample": str(non_null.iloc[0])[:100]}
    
    def _is_datetime(self, series: pd.Series) -> bool:
        if series.dtype.name.startswith("datetime"):
            return True
        try:
            pd.to_datetime(series.head(5))
            return True
        except:
            return False


# ========== 台风特征分析器 ==========
class TyphoonFeatureAnalyzer:
    """台风特征分析器"""
    
    def __init__(self):
        self.logger = Logger("TyphoonFeatureAnalyzer")
        self.field_detector = TyphoonFieldDetector()
        self.data_detector = DataTypeDetector()
        self.theme_config = TYPHOON_THEME_CONFIG["typhoon"]
    
    def analyze_csv(self, csv_path: str, label_columns: List[str] = None) -> Dict:
        """分析台风CSV文件"""
        self.logger.info(f"开始分析台风数据: {csv_path}")
        
        # 读取数据
        df = self._load_csv(csv_path)
        self.logger.info(f"数据加载成功: {df.shape}")
        
        # 检测字段类型
        field_mapping = self.field_detector.classify_fields(df.columns.tolist())
        self.logger.info(f"检测到 {len(field_mapping)} 个台风相关字段")
        
        # 分析每个特征
        features = {}
        ui_mapping = {}
        
        for col in df.columns:
            data_type, type_info = self.data_detector.detect_column_type(df[col])
            
            feature_info = {
                "column_name": col,
                "dtype": str(df[col].dtype),
                "type": data_type.value,
                "null_count": int(df[col].isna().sum()),
                "null_percentage": round(df[col].isna().sum() / len(df) * 100, 2),
                "unique_count": len(df[col].dropna().unique()),
                **type_info
            }
            features[col] = feature_info
            
            # 生成UI配置
            ui_config = self._generate_ui_config(col, feature_info, field_mapping)
            ui_mapping[col] = ui_config
        
        # 确定标签列和特征列
        if label_columns is None:
            label_columns = []
        
        feature_columns = [col for col in df.columns if col not in label_columns]
        
        # 构建元数据
        metadata = AnalysisMetadata(
            csv_path=csv_path,
            shape=df.shape,
            columns=df.columns.tolist(),
            theme="typhoon",
            theme_display_name=self.theme_config["display_name"],
            label_columns=label_columns,
            feature_columns=feature_columns,
            generated_at=datetime.now().isoformat()
        )
        
        result = {
            "metadata": asdict(metadata),
            "features": features,
            "ui_mapping": ui_mapping,
            "field_mapping": field_mapping
        }
        
        self.logger.info(f"分析完成，共 {len(features)} 个特征")
        return result
    
    def _load_csv(self, csv_path: str) -> pd.DataFrame:
        encodings = ["utf-8", "utf-8-sig", "gbk", "gb2312"]
        for encoding in encodings:
            try:
                return pd.read_csv(csv_path, encoding=encoding)
            except UnicodeDecodeError:
                continue
        return pd.read_csv(csv_path, encoding="utf-8", errors="ignore")
    
    def _generate_ui_config(self, col: str, feature_info: Dict, field_mapping: Dict) -> Dict:
        """生成UI配置"""
        field_type = field_mapping.get(col)
        data_type = feature_info["type"]
        
        # 获取显示名称
        display_name = self.theme_config["field_mappings"].get(field_type, col)
        
        # 获取默认范围
        default_range = self.theme_config["default_ranges"].get(field_type, {})
        
        if data_type == DataType.NUMERIC.value:
            return {
                "label": display_name,
                "widget": "number_input",
                "min_value": default_range.get("min", feature_info.get("min", 0)),
                "max_value": default_range.get("max", feature_info.get("max", 100)),
                "value": feature_info.get("mean", 0),
                "step": default_range.get("step", 1),
                "unit": default_range.get("unit", "")
            }
        
        elif data_type == DataType.CATEGORICAL.value:
            return {
                "label": display_name,
                "widget": "selectbox",
                "options": feature_info.get("options", []),
                "index": 0
            }
        
        elif data_type == DataType.DATETIME.value:
            return {
                "label": display_name,
                "widget": "date_input",
                "value": datetime.now().strftime("%Y-%m-%d")
            }
        
        else:
            return {
                "label": display_name,
                "widget": "text_input",
                "value": ""
            }


# ========== 输出管理器 ==========
class OutputManager:
    def save_config(self, config: Dict, output_path: str, format_type: str = "json") -> str:
        """保存配置"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if format_type == "json":
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        elif format_type == "yaml":
            with open(output_path, "w", encoding="utf-8") as f:
                yaml.dump(config, f, allow_unicode=True)
        else:
            self._save_python_config(config, output_path)
        
        return str(output_path)
    
    def _save_python_config(self, config: Dict, output_path: Path):
        """保存Python配置"""
        content = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动生成的台风特征配置文件
生成时间: {config["metadata"]["generated_at"]}
数据来源: {config["metadata"]["csv_path"]}
"""

# 数据集元数据
DATASET_INFO = {config["metadata"]}

# 特征配置
FEATURES_CONFIG = {config["features"]}

# UI映射配置
UI_MAPPING = {config["ui_mapping"]}

# 字段映射
FIELD_MAPPING = {config["field_mapping"]}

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
    return UI_MAPPING.get(field_name, {{}}).get("label", field_name)
'''
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)


# ========== 管理器类 ==========
class TyphoonFeatureManager:
    def __init__(self):
        self.logger = Logger("TyphoonFeatureManager")
        self.analyzer = TyphoonFeatureAnalyzer()
        self.output_manager = OutputManager()
        self._config_data = None
    
    def init(self) -> bool:
        self.logger.info("台风特征分析器初始化完成")
        return True
    
    def load_json(self, config_path: Optional[str] = None) -> bool:
        """加载配置"""
        try:
            if config_path is None:
                config_path = Path(__file__).parent.parent / "config" / "algorithm.json"
            
            if os.path.exists(config_path):
                with open(config_path, "r", encoding="utf-8") as f:
                    full_config = json.load(f)
                
                train_config = full_config.get("train", {})
                algorithm_config = train_config.get("algorithm", {})
                selected = algorithm_config.get("value", ["lstm"])
                first_algo = selected[0] if selected else "lstm"
                
                algo_config = algorithm_config.get("options", {}).get(first_algo, {}).get("trainer", {})
                
                self._config_data = {
                    "csv_path": algo_config.get("csv_path", "dataset/data/processed/train.csv"),
                    "label_columns": algo_config.get("label_columns", ["LAT", "LON", "WMO_WIND", "WMO_PRES"]),
                }
            else:
                self._config_data = {
                    "csv_path": "dataset/data/processed/train.csv",
                    "label_columns": ["LAT", "LON", "WMO_WIND", "WMO_PRES"],
                }
            
            self.logger.info(f"配置加载完成: CSV={self._config_data['csv_path']}")
            return True
        except Exception as e:
            self.logger.error(f"配置加载失败: {e}")
            return False
    
    def run(self) -> Optional[Dict]:
        """运行分析"""
        if not self._config_data:
            self.logger.error("配置未加载")
            return None
        
        csv_path = self._config_data["csv_path"]
        if not os.path.exists(csv_path):
            self.logger.error(f"文件不存在: {csv_path}")
            return None
        
        result = self.analyzer.analyze_csv(
            csv_path=csv_path,
            label_columns=self._config_data["label_columns"]
        )
        
        # 保存配置
        output_path = Path(__file__).parent.parent / "dataset" / "typhoon_features_config.py"
        self.output_manager.save_config(result, str(output_path), "python")
        self.logger.info(f"配置已保存: {output_path}")
        
        return result


# ========== 标准接口 ==========
_manager_instance = None

def init(**kwargs) -> bool:
    global _manager_instance
    _manager_instance = TyphoonFeatureManager()
    return _manager_instance.init()

def load_json(config_path: Optional[str] = None) -> bool:
    return _manager_instance.load_json(config_path)

def run() -> Optional[Dict]:
    return _manager_instance.run()


# ========== 命令行接口 ==========
def main():
    parser = argparse.ArgumentParser(description="台风数据特征分析工具")
    parser.add_argument("csv_path", nargs="?", help="CSV文件路径")
    parser.add_argument("--output", "-o", default="typhoon_features.json", help="输出文件")
    parser.add_argument("--format", "-f", default="json", choices=["json", "yaml", "python"])
    parser.add_argument("--labels", "-l", nargs="+", help="标签列名")
    
    args = parser.parse_args()
    
    if args.csv_path:
        analyzer = TyphoonFeatureAnalyzer()
        result = analyzer.analyze_csv(args.csv_path, args.labels)
        
        output_manager = OutputManager()
        output_manager.save_config(result, args.output, args.format)
        print(f"分析完成，结果保存至: {args.output}")
    else:
        # 标准模式
        if not init():
            print("初始化失败")
            return 1
        if not load_json():
            print("配置加载失败")
            return 1
        result = run()
        if result:
            print("特征分析完成!")
        else:
            print("特征分析失败")
            return 1
    
    return 0


if __name__ == "__main__":
    exit(main())