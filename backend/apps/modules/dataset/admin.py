from django.contrib import admin
from .models import Dataset

@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    """台风数据集管理界面"""
    
    # 列表显示的字段（使用大写字段名）
    list_display = ['id', 'SID', 'NAME', 'ISO_TIME', 'LAT', 'LON', 'WMO_WIND', 'WMO_PRES']
    
    # 可搜索的字段
    search_fields = ['SID', 'NAME']
    
    # 过滤器
    list_filter = ['INTENSITY_CLASS']
    
    # 日期层级
    date_hierarchy = 'ISO_TIME'
    
    # 每页显示数量
    list_per_page = 50