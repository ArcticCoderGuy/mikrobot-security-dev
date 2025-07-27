from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'db-trades', views.TradeViewSet)  # Changed from 'trades' to avoid conflict
router.register(r'sessions', views.TradingSessionViewSet)

urlpatterns = [
    path('api/v1/', include(router.urls)),
]