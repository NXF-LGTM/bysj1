from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DatasetViewSet,
    DatasetFieldsView,
    MapView,
    ChartView,
    SavePredictionView,           # 添加
    GetPredictionHistoryView      # 添加
)

app_name = "dataset_api"

router = DefaultRouter()
router.register(r"dataset", DatasetViewSet, basename="dataset")

urlpatterns = [
    path("", include(router.urls)),
    path("fields/", DatasetFieldsView.as_view(), name="dataset-fields"),
    path("map/", MapView.as_view(), name="dataset-map"),
    path("chart/", ChartView.as_view(), name="dataset-chart"),
    path("save_prediction/", SavePredictionView.as_view(), name="save_prediction"),
    path("predictions/", GetPredictionHistoryView.as_view(), name="predictions"),
]