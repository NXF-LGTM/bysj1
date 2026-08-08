from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("users.api_urls")),  # 改为 api/ 而不是 api/users/users/
    path("api/dataset/", include("dataset.api_urls")),
    path("api/prediction/", include("prediction.urls")),
]