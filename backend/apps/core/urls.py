from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("modules.users.api_urls")),
    path("api/dataset/", include("modules.dataset.api_urls")),
    path("api/prediction/", include("modules.prediction.urls")),
]