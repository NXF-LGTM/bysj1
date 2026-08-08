from django.urls import path
from . import views

app_name = "prediction_api"

urlpatterns = [
    path('typhoons/', views.TyphoonListView.as_view(), name='typhoon-list'),
    path('typhoons/<str:typhoon_id>/track/', views.TyphoonTrackView.as_view(), name='typhoon-track'),
    path('statistics/', views.TyphoonStatisticsView.as_view(), name='typhoon-statistics'),
    path('typhoons/compare/', views.TyphoonCompareView.as_view(), name='typhoon-compare'),
    path('evaluation/', views.ModelEvaluationView.as_view(), name='model-evaluation'),
    path('lstm-predict/<str:typhoon_id>/', views.LSTMForcastView.as_view(), name='lstm-predict'),
]