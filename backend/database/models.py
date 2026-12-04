"""
database/models.py — 所有数据库模型合并（用户 / 数据集 / 预测结果 / 评估结果）
"""
from django.db import models
from django.contrib.auth.models import AbstractUser

# ========================== 角色配置 ==========================
ROLES_CHOICES = [('admin', '管理员'), ('user', '用户')]


# ========================== 1. 用户模型 ==========================
class User(AbstractUser):
    """自定义用户模型，扩展 Django 默认用户模型"""
    role = models.CharField(max_length=30, choices=ROLES_CHOICES, default='admin', verbose_name='管理员')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '管理员'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'


# ========================== 2. 台风数据集 ==========================
class Dataset(models.Model):
    """台风数据集模型"""
    id = models.AutoField(primary_key=True)
    SID = models.CharField(max_length=255, blank=True, null=True)
    NAME = models.CharField(max_length=255, blank=True, null=True)
    ISO_TIME = models.DateTimeField(blank=True, null=True)
    LAT = models.FloatField(blank=True, null=True)
    LON = models.FloatField(blank=True, null=True)
    WMO_WIND = models.FloatField(blank=True, null=True)
    WMO_PRES = models.FloatField(blank=True, null=True)
    DIST2LAND = models.FloatField(blank=True, null=True)
    STORM_SPEED = models.FloatField(blank=True, null=True)
    STORM_DIR = models.FloatField(blank=True, null=True)
    INTENSITY_CLASS = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'dataset'

    def __str__(self):
        return f"{self.SID} - {self.ISO_TIME}"


# ========================== 3. 台风预测结果 ==========================
class TyphoonPrediction(models.Model):
    """台风预测结果表"""

    typhoon_id = models.CharField(max_length=50, verbose_name="台风ID")
    typhoon_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="台风名称")
    forecast_hour = models.IntegerField(verbose_name="预测时效(小时)")  # 6, 12, 18, 24, 36, 48
    pred_lat = models.FloatField(verbose_name="预测纬度")
    pred_lon = models.FloatField(verbose_name="预测经度")
    pred_wind = models.FloatField(verbose_name="预测风速(kt)")
    pred_pressure = models.FloatField(verbose_name="预测气压(hPa)")
    prediction_time = models.DateTimeField(auto_now_add=True, verbose_name="预测创建时间")

    class Meta:
        db_table = 'typhoon_prediction'
        verbose_name = '台风预测结果'
        verbose_name_plural = '台风预测结果'
        ordering = ['-prediction_time', 'typhoon_id', 'forecast_hour']
        indexes = [
            models.Index(fields=['typhoon_id']),
            models.Index(fields=['prediction_time']),
        ]

    def __str__(self):
        return f"{self.typhoon_id} +{self.forecast_hour}h - {self.prediction_time}"


# ========================== 4. 预测评估结果（原 prediction/views -> TyphoonEvaluation）=======
# 注意：原项目里 TyphoonEvaluation 是在 views.py 里通过 serializer 临时定义的，不是 ORM 模型。
# 如果将来要把评估结果存 DB，可以在这里加 Model。
