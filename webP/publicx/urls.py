"""
URL configuration for publicx project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView, TemplateView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("", RedirectView.as_view(url="/app/", permanent=False)),
    path("test/", TemplateView.as_view(template_name="index.html"), name="test-page"),
    # App (páginas separadas)
    path("app/", TemplateView.as_view(template_name="ads.html"), name="app-home"),
    path("app/login/", TemplateView.as_view(template_name="login.html"), name="app-login"),
    path("app/register/", TemplateView.as_view(template_name="register.html"), name="app-register"),
    path("app/register/step2/", TemplateView.as_view(template_name="register_step2.html"), name="app-register-step2"),
    path("app/ads/", TemplateView.as_view(template_name="ads.html"), name="app-ads"),
    path("app/dashboard/", TemplateView.as_view(template_name="dashboard.html"), name="app-dashboard"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/", include("users.urls")),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path('admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
