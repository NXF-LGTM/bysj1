from django.apps import AppConfig


class DatabaseConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'database'
    verbose_name = '数据库层（Models + Queries）'

    def ready(self):
        """Django 启动时预加载 LSTM 模型，避免首次预测请求超时"""
        try:
            from services.prediction_service import get_predictor
            import threading
            # 在后台线程中加载模型，不阻塞 Django 启动
            t = threading.Thread(target=get_predictor, daemon=True, name="lstm-warmup")
            t.start()
            print("[LSTM] 后台预加载模型...")
        except Exception as e:
            print(f"[LSTM] 预加载跳过: {e}")
