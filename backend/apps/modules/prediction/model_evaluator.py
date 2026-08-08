"""
模型评估器 - 计算和保存模型评估指标
"""
import os
import json
from pathlib import Path
import numpy as np
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 使用非GUI后端

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 默认评估输出目录（统一指向存储层：backend/storage/evaluation/model-evaluation）
# 文件位置: backend/apps/modules/prediction/model_evaluator.py
_MODULE_DIR = Path(__file__).resolve().parent                 # backend/apps/modules/prediction
_APPS_DIR = _MODULE_DIR.parent.parent                         # backend/apps
_BACKEND_DIR = _APPS_DIR.parent                                # backend/
DEFAULT_EVAL_DIR = os.path.join(_BACKEND_DIR, 'storage', 'evaluation', 'model-evaluation')


class ModelEvaluator:
    """模型评估器"""

    def __init__(self, output_dir=None):
        # 若调用方未传入，使用统一的存储层目录
        if output_dir is None:
            output_dir = DEFAULT_EVAL_DIR
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def evaluate_predictions(self, predictions, actuals):
        """
        评估预测结果
        Args:
            predictions: 预测值列表 [{lat, lon, wind_speed, pressure}, ...]
            actuals: 实际值列表 [{lat, lon, wind_speed, pressure}, ...]
        Returns:
            评估指标字典
        """
        metrics = {}
        
        # 提取各个维度的数据，将None转换为NaN
        pred_lats = [p['lat'] if p['lat'] is not None else np.nan for p in predictions]
        pred_lons = [p['lon'] if p['lon'] is not None else np.nan for p in predictions]
        pred_winds = [p.get('wind_speed') if p.get('wind_speed') is not None else np.nan for p in predictions]
        pred_pres = [p.get('pressure') if p.get('pressure') is not None else np.nan for p in predictions]
        
        actual_lats = [a['lat'] if a['lat'] is not None else np.nan for a in actuals]
        actual_lons = [a['lon'] if a['lon'] is not None else np.nan for a in actuals]
        actual_winds = [a.get('wind_speed') if a.get('wind_speed') is not None else np.nan for a in actuals]
        actual_pres = [a.get('pressure') if a.get('pressure') is not None else np.nan for a in actuals]
        
        # 计算纬度指标
        metrics['lat'] = self._calculate_metrics(pred_lats, actual_lats, '纬度')
        
        # 计算经度指标
        metrics['lon'] = self._calculate_metrics(pred_lons, actual_lons, '经度')
        
        # 计算风速指标
        if len([w for w in pred_winds if not np.isnan(w)]) > 0:
            metrics['wind'] = self._calculate_metrics(pred_winds, actual_winds, '风速')
        
        # 计算气压指标
        if len([p for p in pred_pres if not np.isnan(p)]) > 0:
            metrics['pressure'] = self._calculate_metrics(pred_pres, actual_pres, '气压')
        
        # 计算路径误差（经纬度的欧氏距离）
        path_errors = []
        for i in range(len(predictions)):
            if not (np.isnan(pred_lats[i]) or np.isnan(actual_lats[i]) or 
                    np.isnan(pred_lons[i]) or np.isnan(actual_lons[i])):
                lat_diff = pred_lats[i] - actual_lats[i]
                lon_diff = pred_lons[i] - actual_lons[i]
                error = np.sqrt(lat_diff**2 + lon_diff**2)
                path_errors.append(error)
        
        if len(path_errors) > 0:
            metrics['path'] = {
                'mean_error': float(np.mean(path_errors)),
                'std_error': float(np.std(path_errors)),
                'max_error': float(np.max(path_errors)),
                'min_error': float(np.min(path_errors)),
            }
        else:
            metrics['path'] = {
                'mean_error': 0,
                'std_error': 0,
                'max_error': 0,
                'min_error': 0,
            }
        
        return metrics
    
    def _calculate_metrics(self, predictions, actuals, name):
        """计算单个维度的评估指标"""
        predictions = np.array(predictions)
        actuals = np.array(actuals)
        
        # 过滤掉NaN值
        valid_mask = ~(np.isnan(predictions) | np.isnan(actuals))
        if not valid_mask.any():
            return {
                'name': name,
                'mse': 0,
                'rmse': 0,
                'mae': 0,
                'r2': 0,
                'mape': 0,
            }
        
        predictions = predictions[valid_mask]
        actuals = actuals[valid_mask]
        
        mse = mean_squared_error(actuals, predictions)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(actuals, predictions)
        r2 = r2_score(actuals, predictions)
        
        # 计算平均绝对百分比误差（MAPE）
        # 避免除零
        mask = actuals != 0
        if mask.any():
            mape = np.mean(np.abs((actuals[mask] - predictions[mask]) / actuals[mask])) * 100
        else:
            mape = 0
        
        return {
            'name': name,
            'mse': float(mse),
            'rmse': float(rmse),
            'mae': float(mae),
            'r2': float(r2),
            'mape': float(mape),
        }
    
    def plot_error_distribution(self, predictions, actuals, output_file='error_distribution.png'):
        """绘制误差分布图（只包含纬度和经度）"""
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        fig.suptitle('路径预测误差分布', fontsize=16, fontweight='bold')
        
        # 提取数据，将None转换为NaN
        pred_lats = np.array([p['lat'] if p['lat'] is not None else np.nan for p in predictions])
        pred_lons = np.array([p['lon'] if p['lon'] is not None else np.nan for p in predictions])
        
        actual_lats = np.array([a['lat'] if a['lat'] is not None else np.nan for a in actuals])
        actual_lons = np.array([a['lon'] if a['lon'] is not None else np.nan for a in actuals])
        
        # 计算误差
        lat_errors = pred_lats - actual_lats
        lon_errors = pred_lons - actual_lons
        
        # 过滤NaN值
        lat_errors = lat_errors[~np.isnan(lat_errors)]
        lon_errors = lon_errors[~np.isnan(lon_errors)]
        
        # 绘制纬度误差分布
        axes[0].hist(lat_errors, bins=20, color='skyblue', edgecolor='black', alpha=0.7)
        axes[0].axvline(0, color='red', linestyle='--', linewidth=2)
        axes[0].set_title(f'纬度误差分布 (MAE={np.mean(np.abs(lat_errors)):.2f}°)')
        axes[0].set_xlabel('误差 (°)')
        axes[0].set_ylabel('频数')
        axes[0].grid(alpha=0.3)
        
        # 绘制经度误差分布
        axes[1].hist(lon_errors, bins=20, color='lightgreen', edgecolor='black', alpha=0.7)
        axes[1].axvline(0, color='red', linestyle='--', linewidth=2)
        axes[1].set_title(f'经度误差分布 (MAE={np.mean(np.abs(lon_errors)):.2f}°)')
        axes[1].set_xlabel('误差 (°)')
        axes[1].set_ylabel('频数')
        axes[1].grid(alpha=0.3)
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, output_file)
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        return output_path
    
    def plot_prediction_vs_actual(self, predictions, actuals, output_file='prediction_vs_actual.png'):
        """绘制预测值vs实际值散点图（只包含纬度和经度）"""
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        fig.suptitle('路径预测值 vs 实际值', fontsize=16, fontweight='bold')
        
        # 提取数据，将None转换为NaN
        pred_lats = np.array([p['lat'] if p['lat'] is not None else np.nan for p in predictions])
        pred_lons = np.array([p['lon'] if p['lon'] is not None else np.nan for p in predictions])
        
        actual_lats = np.array([a['lat'] if a['lat'] is not None else np.nan for a in actuals])
        actual_lons = np.array([a['lon'] if a['lon'] is not None else np.nan for a in actuals])
        
        # 过滤NaN值
        lat_mask = ~(np.isnan(pred_lats) | np.isnan(actual_lats))
        lon_mask = ~(np.isnan(pred_lons) | np.isnan(actual_lons))
        
        pred_lats_clean = pred_lats[lat_mask]
        actual_lats_clean = actual_lats[lat_mask]
        pred_lons_clean = pred_lons[lon_mask]
        actual_lons_clean = actual_lons[lon_mask]
        
        # 纬度
        if len(pred_lats_clean) > 0:
            axes[0].scatter(actual_lats_clean, pred_lats_clean, alpha=0.6, s=50)
            axes[0].plot([actual_lats_clean.min(), actual_lats_clean.max()], 
                         [actual_lats_clean.min(), actual_lats_clean.max()], 
                         'r--', linewidth=2, label='理想预测')
        axes[0].set_xlabel('实际纬度 (°)')
        axes[0].set_ylabel('预测纬度 (°)')
        axes[0].set_title('纬度预测')
        axes[0].legend()
        axes[0].grid(alpha=0.3)
        
        # 经度
        if len(pred_lons_clean) > 0:
            axes[1].scatter(actual_lons_clean, pred_lons_clean, alpha=0.6, s=50, color='green')
            axes[1].plot([actual_lons_clean.min(), actual_lons_clean.max()], 
                         [actual_lons_clean.min(), actual_lons_clean.max()], 
                         'r--', linewidth=2, label='理想预测')
        axes[1].set_xlabel('实际经度 (°)')
        axes[1].set_ylabel('预测经度 (°)')
        axes[1].set_title('经度预测')
        axes[1].legend()
        axes[1].grid(alpha=0.3)
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, output_file)
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        return output_path
    
    def save_metrics(self, metrics, output_file='metrics.json'):
        """保存评估指标到JSON文件"""
        output_path = os.path.join(self.output_dir, output_file)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(metrics, f, indent=2, ensure_ascii=False)
        return output_path