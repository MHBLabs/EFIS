from django.conf import settings
from django.contrib import admin
from django.contrib.staticfiles.views import serve as serve_admin
from django.urls import path
from django.views.static import serve

from markets import views

# Local development only. Production requires a static asset server.
urlpatterns = [
    path("", views.dashboard),
    path("assets/<path:path>", serve, {"document_root": settings.DASHBOARD / "assets"}),
    path("static/<path:path>", serve_admin, {"insecure": True}),
    path("admin/", admin.site.urls),
    path("api/v1/providers/", views.providers),
    path("api/v1/collections/", views.collections),
    path("api/v1/data-quality/", views.quality),
    path("api/v1/instruments/<str:symbol>/comparison/", views.comparison),
    path("api/health/", views.health),
    path("api/overview/", views.overview),
    path("api/instruments/<str:symbol>/history/", views.history),
    path("api/refresh/", views.refresh),
]
