from django.db import models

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