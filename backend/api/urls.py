"""
api/urls.py — 所有 API 路由统一入口
对应原模块：users (api/users/) + dataset (api/dataset/) + prediction (api/prediction/)
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from api.views_auth import UserViewSet
from api.views_dataset import (
    DatasetViewSet,
    DatasetFieldsView,
    MapView,
    ChartView,
    SavePredictionView,
    GetPredictionHistoryView,
)
from api.views_prediction import (
    TyphoonListView,
    TyphoonTrackView,
    TyphoonStatisticsView,
    TyphoonCompareView,
    ModelEvaluationView,
    LSTMForcastView,
)

# ---------- 用户模块 router（注册到 api/users/）----------
users_router = DefaultRouter()
users_router.register(r'users', UserViewSet, basename='user')

# ---------- 数据集模块 router（注册到 api/dataset/）----------
dataset_router = DefaultRouter()
dataset_router.register(r'dataset', DatasetViewSet, basename='dataset')

# ---------- 总路由 ----------
urlpatterns = [
    # --- users（api/users/...）---
    path('', include(users_router.urls)),

    # --- dataset（api/dataset/...）---
    path('dataset/', include(dataset_router.urls)),
    path('dataset/fields/', DatasetFieldsView.as_view(), name='dataset-fields'),
    path('dataset/map/', MapView.as_view(), name='dataset-map'),
    path('dataset/chart/', ChartView.as_view(), name='dataset-chart'),
    path('dataset/save_prediction/', SavePredictionView.as_view(), name='save_prediction'),
    path('dataset/predictions/', GetPredictionHistoryView.as_view(), name='predictions'),

    # --- prediction（api/prediction/...）---
    path('prediction/typhoons/', TyphoonListView.as_view(), name='typhoon-list'),
    path('prediction/typhoons/<str:typhoon_id>/track/', TyphoonTrackView.as_view(), name='typhoon-track'),
    path('prediction/statistics/', TyphoonStatisticsView.as_view(), name='typhoon-statistics'),
    path('prediction/typhoons/compare/', TyphoonCompareView.as_view(), name='typhoon-compare'),
    path('prediction/evaluation/', ModelEvaluationView.as_view(), name='model-evaluation'),
    path('prediction/lstm-predict/<str:typhoon_id>/', LSTMForcastView.as_view(), name='lstm-predict'),
]
