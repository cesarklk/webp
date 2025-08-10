from django.urls import path
from .views import (
    HealthCheck,
    RegisterStep1View,
    RegisterStep2View,
    ProfileMeView,
    ProfilePhotoListCreateView,
    ProfilePhotoDeleteView,
    AdCreateView,
    MyAdsListView,
    AdsPublicListView,
)

urlpatterns = [
    path("health/", HealthCheck.as_view(), name="health"),
    path("register/step1/", RegisterStep1View.as_view(), name="register-step1"),
    path("register/step2/", RegisterStep2View.as_view(), name="register-step2"),
    # Fase 3: Perfil y fotos
    path("me/", ProfileMeView.as_view(), name="me"),
    path("me/photos/", ProfilePhotoListCreateView.as_view(), name="me-photos"),
    path("me/photos/<int:pk>/", ProfilePhotoDeleteView.as_view(), name="me-photo-delete"),
    # Fase 3: Anuncios
    path("ads/", AdsPublicListView.as_view(), name="ads-public-list"),
    path("me/ads/", MyAdsListView.as_view(), name="my-ads"),
    path("me/ads/create/", AdCreateView.as_view(), name="ad-create"),
]
