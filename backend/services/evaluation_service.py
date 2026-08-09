"""
services/evaluation_service.py — 模型评估器（计算/保存评估指标）
评估产物统一落盘到 backend/storage/evaluation/
"""
import os
import json
from pathlib import Path
import numpy as np
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 相对路径：backend/services/evaluation_service.py → 往上 1 层 = backend/
_MODULE_DIR = Path(__file__).resolve().parent
_BACKEND_DIR = _MODULE_DIR.parent
DEFAULT_EVAL_DIR = os.path.join(_BACKEND_DIR, 'storage', 'evaluation')


class ModelEvaluator:

    def __init__(self, output_dir=None):
        if output_dir is None:
            output_dir = DEFAULT_EVAL_DIR
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def evaluate_predictions(self, predictions, actuals):
        metrics = {}
        pred_lats = [p['lat'] if p['lat'] is not None else np.nan for p in predictions]
        pred_lons = [p['lon'] if p['lon'] is not None else np.nan for p in predictions]
        pred_winds = [p.get('wind_speed') if p.get('wind_speed') is not None else np.nan for p in predictions]
        pred_pres = [p.get('pressure') if p.get('pressure') is not None else np.nan for p in predictions]

        actual_lats = [a['lat'] if a['lat'] is not None else np.nan for a in actuals]
        actual_lons = [a['lon'] if a['lon'] is not None else np.nan for a in actuals]
        actual_winds = [a.get('wind_speed') if a.get('wind_speed') is not None else np.nan for a in actuals]
        actual_pres = [a.get('pressure') if a.get('pressure') is not None else np.nan for a in actuals]

        metrics['lat'] = self._calculate_metrics(pred_lats, actual_lats, '纬度')
        metrics['lon'] = self._calculate_metrics(pred_lons, actual_lons, '经度')
        if len([w for w in pred_winds if not np.isnan(w)]) > 0:
            metrics['wind'] = self._calculate_metrics(pred_winds, actual_winds, '风速')
        if len([p for p in pred_pres if not np.isnan(p)]) > 0:
            metrics['pressure'] = self._calculate_metrics(pred_pres, actual_pres, '气压')

        path_errors = []
        for i in range(len(predictions)):
            if not (np.isnan(pred_lats[i]) or np.isnan(actual_lats[i]) or
                    np.isnan(pred_lons[i]) or np.isnan(actual_lons[i])):
                lat_diff = pred_lats[i] - actual_lats[i]
                lon_diff = pred_lons[i] - actual_lons[i]
                path_errors.append(np.sqrt(lat_diff ** 2 + lon_diff ** 2))
        if len(path_errors) > 0:
            metrics['path'] = {
                'mean_error': float(np.mean(path_errors)),
                'std_error': float(np.std(path_errors)),
                'max_error': float(np.max(path_errors)),
                'min_error': float(np.min(path_errors)),
            }
        else:
            metrics['path'] = {'mean_error': 0, 'std_error': 0, 'max_error': 0, 'min_error': 0}
        return metrics

    @staticmethod
    def _calculate_metrics(predictions, actuals, name):
        predictions = np.array(predictions)
        actuals = np.array(actuals)
        valid_mask = ~(np.isnan(predictions) | np.isnan(actuals))
        if not valid_mask.any():
            return {'name': name, 'mse': 0, 'rmse': 0, 'mae': 0, 'r2': 0, 'mape': 0}
        predictions = predictions[valid_mask]
        actuals = actuals[valid_mask]
        mse = mean_squared_error(actuals, predictions)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(actuals, predictions)
        r2 = r2_score(actuals, predictions)
        mask = actuals != 0
        mape = (np.mean(np.abs((actuals[mask] - predictions[mask]) / actuals[mask])) * 100) if mask.any() else 0
        return {
            'name': name,
            'mse': float(mse),
            'rmse': float(rmse),
            'mae': float(mae),
            'r2': float(r2),
            'mape': float(mape),
        }

    def plot_error_distribution(self, predictions, actuals, output_file='error_distribution.png'):
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        fig.suptitle('路径预测误差分布', fontsize=16, fontweight='bold')
        pred_lats = np.array([p['lat'] if p['lat'] is not None else np.nan for p in predictions])
        pred_lons = np.array([p['lon'] if p['lon'] is not None else np.nan for p in predictions])
        actual_lats = np.array([a['lat'] if a['lat'] is not None else np.nan for a in actuals])
        actual_lons = np.array([a['lon'] if a['lon'] is not None else np.nan for a in actuals])
        lat_errors = pred_lats - actual_lats
        lon_errors = pred_lons - actual_lons
        lat_errors = lat_errors[~np.isnan(lat_errors)]
        lon_errors = lon_errors[~np.isnan(lon_errors)]

        axes[0].hist(lat_errors, bins=20, color='skyblue', edgecolor='black', alpha=0.7)
        axes[0].axvline(0, color='red', linestyle='--', linewidth=2)
        axes[0].set_title(f'纬度误差分布 (MAE={np.mean(np.abs(lat_errors)):.2f}°)')
        axes[0].set_xlabel('误差 (°)')
        axes[0].set_ylabel('频数')
        axes[0].grid(alpha=0.3)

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
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        fig.suptitle('路径预测值 vs 实际值', fontsize=16, fontweight='bold')
        pred_lats = np.array([p['lat'] if p['lat'] is not None else np.nan for p in predictions])
        pred_lons = np.array([p['lon'] if p['lon'] is not None else np.nan for p in predictions])
        actual_lats = np.array([a['lat'] if a['lat'] is not None else np.nan for a in actuals])
        actual_lons = np.array([a['lon'] if a['lon'] is not None else np.nan for a in actuals])
        lat_mask = ~(np.isnan(pred_lats) | np.isnan(actual_lats))
        lon_mask = ~(np.isnan(pred_lons) | np.isnan(actual_lons))
        pred_lats_clean, actual_lats_clean = pred_lats[lat_mask], actual_lats[lat_mask]
        pred_lons_clean, actual_lons_clean = pred_lons[lon_mask], actual_lons[lon_mask]

        if len(pred_lats_clean) > 0:
            axes[0].scatter(actual_lats_clean, pred_lats_clean, alpha=0.6, s=50)
            axes[0].plot(
                [actual_lats_clean.min(), actual_lats_clean.max()],
                [actual_lats_clean.min(), actual_lats_clean.max()],
                'r--', linewidth=2, label='理想预测'
            )
        axes[0].set_xlabel('实际纬度 (°)')
        axes[0].set_ylabel('预测纬度 (°)')
        axes[0].set_title('纬度预测')
        axes[0].legend()
        axes[0].grid(alpha=0.3)

        if len(pred_lons_clean) > 0:
            axes[1].scatter(actual_lons_clean, pred_lons_clean, alpha=0.6, s=50, color='green')
            axes[1].plot(
                [actual_lons_clean.min(), actual_lons_clean.max()],
                [actual_lons_clean.min(), actual_lons_clean.max()],
                'r--', linewidth=2, label='理想预测'
            )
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
        output_path = os.path.join(self.output_dir, output_file)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(metrics, f, indent=2, ensure_ascii=False)
        return output_path
