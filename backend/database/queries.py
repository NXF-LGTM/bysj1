"""
database/queries.py — "调用数据库"统一入口
推荐：所有 views / services 里涉及到 ORM 查询的"多条件/复用"逻辑，都封装在这里。
单次简单查询（User.objects.all()）可以直接写，但复杂查询尽量来这里。
"""
from typing import Optional, List, Dict
from django.contrib.auth import get_user_model
from .models import Dataset, TyphoonPrediction

User = get_user_model()


# ------------------------------ 用户 ------------------------------
def list_users(only_active: bool = True):
    qs = User.objects.all()
    if only_active:
        qs = qs.filter(is_active=True)
    return qs.order_by('-date_joined')


def get_user_by_username(username: str) -> Optional[User]:
    return User.objects.filter(username=username).first()


# ------------------------------ 数据集 ------------------------------
def list_datasets(typhoon_id: Optional[str] = None):
    qs = Dataset.objects.all()
    if typhoon_id:
        qs = qs.filter(SID=typhoon_id)
    return qs.order_by('SID', 'ISO_TIME')


def list_distinct_typhoons(limit: int = 500) -> List[Dict]:
    """返回唯一的台风列表 [{SID, NAME, 记录数, 最早时间, 最晚时间}]"""
    from django.db.models import Count, Min, Max
    return list(
        Dataset.objects.values('SID', 'NAME')
        .annotate(count=Count('id'), t_min=Min('ISO_TIME'), t_max=Max('ISO_TIME'))
        .order_by('-count')[:limit]
    )


# ------------------------------ 预测结果 ------------------------------
def list_predictions(typhoon_id: Optional[str] = None, forecast_hour: Optional[int] = None):
    qs = TyphoonPrediction.objects.all()
    if typhoon_id:
        qs = qs.filter(typhoon_id=typhoon_id)
    if forecast_hour is not None:
        qs = qs.filter(forecast_hour=forecast_hour)
    return qs
