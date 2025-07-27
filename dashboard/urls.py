from django.urls import path
from . import views, api_views
from .phase4_monitoring_api import (
    real_time_dashboard,
    scaling_status,
    advanced_metrics,
    health_check,
    Phase4MonitoringWebSocket
)
from .mt5_demo_api import (
    mt5_demo_status,
    test_demo_trade,
    demo_account_positions,
    close_demo_position,
    demo_trading_dashboard
)
from .live_mt5_api import (
    LiveAccountManagementView,
    LiveAccountDataView,
    LiveTradesView,
    TradeActionView,
    LiveServiceControlView
)

app_name = 'dashboard'

urlpatterns = [
    path('', views.index_view, name='index'),
    path('main/', views.dashboard_view, name='dashboard'),
    path('settings/', views.settings_view, name='settings'),
    path('qa/', views.qa_dashboard_view, name='qa_dashboard'),
    path('hello/', views.hello_dashboard, name='hello_dashboard'),
    path('new-design/', views.new_design_preview, name='new_design_preview'),
    path('functional-design/', views.functional_design, name='functional_design'),
    path('run-qa-tests/', views.run_qa_tests_manual, name='run_qa_tests'),
    
    # API endpoints for real-time data
    path('api/live-trades/', api_views.live_trades_api, name='live_trades_api'),
    path('api/live-account/', api_views.live_account_api, name='live_account_api'),
    path('api/live-data/', api_views.live_all_data_api, name='live_data_api'),
    
    # Phase 4 Part 2: Scaling & Monitoring API endpoints
    path('api/monitoring/real-time/', real_time_dashboard, name='phase4_real_time_dashboard'),
    path('api/monitoring/scaling/', scaling_status, name='phase4_scaling_status'),
    path('api/monitoring/advanced/', advanced_metrics, name='phase4_advanced_metrics'),
    path('api/monitoring/health/', health_check, name='phase4_health_check'),
    path('api/monitoring/live/', Phase4MonitoringWebSocket.as_view(), name='phase4_live_monitoring'),
    
    # MT5 Demo Trading API endpoints
    path('api/mt5/demo-status/', mt5_demo_status, name='mt5_demo_status'),
    path('api/mt5/test-trade/', test_demo_trade, name='test_demo_trade'),
    path('api/mt5/positions/', demo_account_positions, name='demo_account_positions'),
    path('api/mt5/close-position/', close_demo_position, name='close_demo_position'),
    path('api/mt5/dashboard/', demo_trading_dashboard, name='demo_trading_dashboard'),
    
    # Live MT5 Trading API endpoints - Real-time Account Management
    path('api/live/accounts/', LiveAccountManagementView.as_view(), name='live_account_management'),
    path('api/live/accounts/<int:login>/', LiveAccountDataView.as_view(), name='live_account_data'),
    path('api/live/trades/', LiveTradesView.as_view(), name='live_trades'),
    path('api/live/trades/<int:login>/', LiveTradesView.as_view(), name='live_account_trades'),
    path('api/live/actions/', TradeActionView.as_view(), name='live_trade_actions'),
    path('api/live/service/', LiveServiceControlView.as_view(), name='live_service_control'),
]