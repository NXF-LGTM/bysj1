# dataset/config.py
# 字段配置 - 使用大写字段名匹配模型

dataset_info = [
    {"field": "SID", "original": "SID", "display_name": "台风ID", "data_type": "string"},
    {"field": "NAME", "original": "NAME", "display_name": "台风名称", "data_type": "string"},
    {"field": "ISO_TIME", "original": "ISO_TIME", "display_name": "时间戳", "data_type": "datetime"},
    {"field": "LAT", "original": "LAT", "display_name": "纬度", "data_type": "float"},
    {"field": "LON", "original": "LON", "display_name": "经度", "data_type": "float"},
    {"field": "WMO_WIND", "original": "WMO_WIND", "display_name": "风速", "data_type": "float"},
    {"field": "WMO_PRES", "original": "WMO_PRES", "display_name": "气压", "data_type": "float"},
    {"field": "DIST2LAND", "original": "DIST2LAND", "display_name": "离岸距离", "data_type": "float"},
    {"field": "STORM_SPEED", "original": "STORM_SPEED", "display_name": "移动速度", "data_type": "float"},
    {"field": "STORM_DIR", "original": "STORM_DIR", "display_name": "移动方向", "data_type": "float"},
    {"field": "INTENSITY_CLASS", "original": "INTENSITY_CLASS", "display_name": "强度等级", "data_type": "string"},
]

# LSTM训练配置
lstm_config = {
    "input_features": ["LAT", "LON", "WMO_WIND", "WMO_PRES", "DIST2LAND", "STORM_SPEED", "STORM_DIR"],
    "output_labels": ["LAT", "LON", "WMO_WIND", "WMO_PRES"],
    "sequence_length": 5,
    "hidden_size": 128,
    "num_epochs": 200,
    "learning_rate": 0.001,
}