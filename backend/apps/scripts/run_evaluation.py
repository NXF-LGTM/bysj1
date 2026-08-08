"""
运行模型评估 - 生成真实评估数据
"""
import os
import sys
import django

# 设置 Django 环境
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))  # backend/apps/scripts
APPS_ROOT = os.path.dirname(SCRIPT_DIR)                  # backend/apps
sys.path.insert(0, APPS_ROOT)                            # Django 能找到 core, modules
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from modules.dataset.models import Dataset
from modules.prediction.lstm_service import get_predictor
from modules.prediction.model_evaluator import ModelEvaluator

def run_evaluation():
    print("=" * 60)
    print("开始模型评估...")
    print("=" * 60)
    
    # 获取预测器
    predictor = get_predictor()
    
    if predictor.model is None:
        print("错误: LSTM 模型未加载，请先训练模型")
        return
    
    # 获取所有台风数据
    all_data = Dataset.objects.all().order_by('SID', 'ISO_TIME')
    print(f"加载了 {all_data.count()} 条记录")
    
    # 按台风分组
    typhoon_data = {}
    for record in all_data:
        sid = record.SID
        if sid not in typhoon_data:
            typhoon_data[sid] = []
        typhoon_data[sid].append({
            'lat': float(record.LAT) if record.LAT else 0,
            'lon': float(record.LON) if record.LON else 0,
            'wmo_wind': float(record.WMO_WIND) if record.WMO_WIND else 50,
            'wmo_pres': float(record.WMO_PRES) if record.WMO_PRES else 1000,
            'dist2land': float(record.DIST2LAND) if record.DIST2LAND else 500,
            'storm_speed': float(record.STORM_SPEED) if record.STORM_SPEED else 10,
            'storm_dir': float(record.STORM_DIR) if record.STORM_DIR else 270,
        })
    
    print(f"共 {len(typhoon_data)} 个台风")
    
    # 存储预测和实际值
    all_predictions = []
    all_actuals = []
    
    for sid, points in typhoon_data.items():
        if len(points) < 6:
            continue
        
        # 对每个台风，用前5个点预测第6个点
        history = points[:5]
        actual = points[5]
        
        prediction = predictor.predict_next(history)
        
        if prediction:
            all_predictions.append({
                'lat': prediction['lat'],
                'lon': prediction['lon'],
                'wind_speed': prediction['wind'],
                'pressure': prediction['pressure']
            })
            all_actuals.append({
                'lat': actual['lat'],
                'lon': actual['lon'],
                'wind_speed': actual['wmo_wind'],
                'pressure': actual['wmo_pres']
            })
    
    print(f"共 {len(all_predictions)} 个预测样本")
    
    if len(all_predictions) == 0:
        print("没有足够的预测样本")
        return
    
    # 评估
    evaluator = ModelEvaluator()
    metrics = evaluator.evaluate_predictions(all_predictions, all_actuals)
    
    print("\n评估结果:")
    print(f"纬度预测 - MAE: {metrics['lat']['mae']:.4f}, RMSE: {metrics['lat']['rmse']:.4f}, R2: {metrics['lat']['r2']:.4f}")
    print(f"经度预测 - MAE: {metrics['lon']['mae']:.4f}, RMSE: {metrics['lon']['rmse']:.4f}, R2: {metrics['lon']['r2']:.4f}")
    print(f"路径误差 - 平均: {metrics['path']['mean_error']:.4f}°, 最大: {metrics['path']['max_error']:.4f}°")
    
    # 生成图表
    evaluator.plot_error_distribution(all_predictions, all_actuals)
    evaluator.plot_prediction_vs_actual(all_predictions, all_actuals)
    
    # 保存指标
    evaluator.save_metrics(metrics)
    
    print(f"\n评估完成！结果保存在: {evaluator.output_dir}")
    print("=" * 60)

if __name__ == "__main__":
    run_evaluation()