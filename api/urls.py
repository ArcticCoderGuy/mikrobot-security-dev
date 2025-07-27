# API URLs for React Frontend Integration
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()

urlpatterns = [
    # Account endpoints
    path('account/info/', views.AccountInfoView.as_view(), name='account-info'),
    path('account/balance/', views.AccountBalanceView.as_view(), name='account-balance'),
    path('test/session14/', views.Session14TestView.as_view(), name='session14-test'),
    
    # Trades endpoints  
    path('trades/', views.TradeListView.as_view(), name='trades-list'),
    path('trades/<int:pk>/', views.TradeDetailView.as_view(), name='trade-detail'),
    path('trades/<int:pk>/close/', views.TradeCloseView.as_view(), name='trade-close'),
    path('trades/close-all/', views.TradeCloseAllView.as_view(), name='trades-close-all'),
    
    # Signals endpoints
    path('signals/', views.SignalListView.as_view(), name='signals-list'), 
    path('signals/<int:pk>/', views.SignalDetailView.as_view(), name='signal-detail'),
    path('signals/<int:pk>/approve/', views.SignalApproveView.as_view(), name='signal-approve'),
    path('signals/<int:pk>/reject/', views.SignalRejectView.as_view(), name='signal-reject'),
    path('signals/<int:pk>/execute/', views.SignalExecuteView.as_view(), name='signal-execute'),
    
    # System endpoints
    path('system/status/', views.SystemStatusView.as_view(), name='system-status'),
    path('system/health/', views.SystemHealthView.as_view(), name='system-health'),
    
    # Analytics endpoints
    path('analytics/metrics/', views.AnalyticsMetricsView.as_view(), name='analytics-metrics'),
    path('analytics/daily-pnl/', views.DailyPnLView.as_view(), name='daily-pnl'),
    
    # U-Cell endpoints (Session #8 Integration)
    path('u-cell/metrics/', views.UCellMetricsView.as_view(), name='ucell-metrics'),
    path('u-cell/six-sigma-report/', views.SixSigmaReportView.as_view(), name='six-sigma-report'),
    
    # Enterprise Strategy endpoints (Session #8 Integration)
    path('enterprise/metrics/', views.EnterpriseMetricsView.as_view(), name='enterprise-metrics'),
    path('enterprise/weekly-goals/', views.WeeklyGoalsView.as_view(), name='weekly-goals'),
    
    # Settings endpoints
    path('settings/', views.SettingsView.as_view(), name='settings'),
    path('settings/risk/', views.RiskSettingsView.as_view(), name='risk-settings'),
]