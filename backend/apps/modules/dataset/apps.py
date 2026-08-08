from django.apps import AppConfig

class DatasetConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "modules.dataset"
    verbose_name = "台风数据集"

    def ready(self):
        """应用初始化"""
        # 这里可以添加启动时的初始化代码
        pass