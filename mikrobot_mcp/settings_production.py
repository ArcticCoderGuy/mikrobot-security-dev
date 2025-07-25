"""
MikroBot MCP Production Settings
High-performance, fault-tolerant configuration for live trading
"""
import os
import json
import logging.config
from pathlib import Path
from .settings import *

# Build paths
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
# No fallback - DJANGO_SECRET_KEY must be set in environment
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')
if not SECRET_KEY:
    raise ValueError('DJANGO_SECRET_KEY environment variable must be set for production')

# Production mode
DEBUG = False
# Production ALLOWED_HOSTS - Must be configured for deployment
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Database - PostgreSQL for production
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'mikrobot_production'),
        'USER': os.environ.get('DB_USER', 'mikrobot_user'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),  # No fallback for security
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
        'OPTIONS': {
            'sslmode': 'prefer',
        },
        'CONN_MAX_AGE': 600,  # Connection pooling
        'CONN_HEALTH_CHECKS': True,
    }
}

# Cache - Redis for production with enhanced performance
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': f"redis://{os.environ.get('REDIS_HOST', 'localhost')}:{os.environ.get('REDIS_PORT', '6379')}/1",
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'CONNECTION_POOL_KWARGS': {
                'max_connections': 100,
                'retry_on_timeout': True,
                'socket_connect_timeout': 5,
                'socket_timeout': 5,
                'socket_keepalive': True,
                'socket_keepalive_options': {
                    'TCP_KEEPIDLE': 1,
                    'TCP_KEEPINTVL': 3, 
                    'TCP_KEEPCNT': 5,
                }
            },
            'COMPRESSOR': 'django_redis.compressors.zlib.ZlibCompressor',
            'SERIALIZER': 'django_redis.serializers.json.JSONSerializer',
        },
        'KEY_PREFIX': 'mikrobot_prod',
        'TIMEOUT': 300,  # Default 5 minutes
    }
}

# Session storage in Redis
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'default'

# Kafka Configuration
KAFKA_CONFIG = {
    'bootstrap_servers': [os.environ.get('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')],
    'security_protocol': 'PLAINTEXT',
    'api_version': (2, 8, 1),
    'client_id': 'mikrobot-mcp',
    'group_id': 'mikrobot-mcp-group',
    'auto_offset_reset': 'latest',
    'enable_auto_commit': True,
    'auto_commit_interval_ms': 1000,
    'max_poll_records': 500,
    'max_poll_interval_ms': 300000,
    'session_timeout_ms': 30000,
    'heartbeat_interval_ms': 10000,
    'retry_backoff_ms': 100,
    'request_timeout_ms': 30000,
}

# Kafka Topics Configuration
KAFKA_TOPICS = {
    'PURE_SIGNALS': 'pure-signals',
    'PROCESSED_SIGNALS': 'processed-signals', 
    'TRADE_EXECUTIONS': 'trade-executions',
    'SYSTEM_EVENTS': 'system-events',
}

# MCP Agent Configuration
MCP_CONFIG = {
    'AGENT_NAME': 'mikrobot-mcp-agent',
    'PROCESSING_THREADS': 4,
    'HEARTBEAT_INTERVAL': 10,  # seconds
    'MAX_SIGNALS_PER_MINUTE': 100,
    'AUTO_RESTART_ENABLED': True,
    'FAILURE_THRESHOLD': 3,
    'RESTART_DELAY_SECONDS': 30,
}

# Structured JSON Logging Configuration
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            'class': 'pythonjsonlogger.jsonlogger.JsonFormatter',
            'format': '%(asctime)s %(name)s %(levelname)s %(message)s %(pathname)s %(lineno)d'
        },
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'trading': {
            'class': 'pythonjsonlogger.jsonlogger.JsonFormatter',
            'format': '%(asctime)s %(name)s %(levelname)s %(message)s %(signal_id)s %(symbol)s %(direction)s'
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'json',
            'level': 'INFO',
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'mikrobot_mcp.log',
            'maxBytes': 1024*1024*100,  # 100MB
            'backupCount': 10,
            'formatter': 'json',
            'level': 'INFO',
        },
        'trading_file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'trading.log',
            'maxBytes': 1024*1024*50,   # 50MB
            'backupCount': 20,
            'formatter': 'trading',
            'level': 'INFO',
        },
        'error_file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'errors.log',
            'maxBytes': 1024*1024*50,   # 50MB
            'backupCount': 5,
            'formatter': 'json',
            'level': 'ERROR',
        }
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': True,
        },
        'mikrobot.mcp': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
        'mikrobot.trading': {
            'handlers': ['console', 'trading_file'],
            'level': 'INFO',
            'propagate': False,
        },
        'mikrobot.signals': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
        'kafka': {
            'handlers': ['console', 'file'],
            'level': 'WARNING',
            'propagate': False,
        }
    },
    'root': {
        'handlers': ['console', 'file', 'error_file'],
        'level': 'WARNING',
    }
}

# Security Settings - Above Robust™ Production Configuration
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_HSTS_SECONDS = int(os.environ.get('SECURE_HSTS_SECONDS', '31536000'))  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# HTTPS and Cookie Security
SECURE_SSL_REDIRECT = os.environ.get('SECURE_SSL_REDIRECT', 'True').lower() == 'true'
SESSION_COOKIE_SECURE = os.environ.get('SESSION_COOKIE_SECURE', 'True').lower() == 'true'
CSRF_COOKIE_SECURE = os.environ.get('CSRF_COOKIE_SECURE', 'True').lower() == 'true'
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Performance Settings
USE_TZ = True
USE_I18N = False  # Disable if not needed for performance
USE_L10N = False  # Disable if not needed for performance

# Database Connection Pooling
DATABASE_POOL_ARGS = {
    'max_overflow': 20,
    'pool_pre_ping': True,
    'pool_recycle': 3600,
}

# Static files (CSS, JavaScript, Images)
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATIC_URL = '/static/'

# Media files
MEDIA_ROOT = BASE_DIR / 'media'
MEDIA_URL = '/media/'

# Email configuration (for alerts)
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'mikrobot@example.com')

# Alert Configuration
ALERT_CONFIG = {
    'EMAIL_ALERTS': True,
    'SMS_ALERTS': False,  # Implement if needed
    'DISCORD_WEBHOOK_URL': os.environ.get('DISCORD_ALERT_WEBHOOK', ''),
    'ALERT_LEVELS': {
        'CRITICAL': ['email', 'discord'],
        'ERROR': ['email'],
        'WARNING': ['discord'],
        'INFO': [],
    }
}

# Create logs directory if it doesn't exist
(BASE_DIR / 'logs').mkdir(exist_ok=True)

# MT5 Configuration (production) - Secure, no hardcoded credentials
MT5_CONFIG = {
    'login': int(os.environ.get('MT5_LOGIN', '0')) if os.environ.get('MT5_LOGIN') else None,
    'password': os.environ.get('MT5_PASSWORD'),  # No fallback - must be in environment
    'server': os.environ.get('MT5_SERVER'),      # No fallback - must be in environment
    'timeout': 10000,
    'portable': False,
}

# Validate MT5 production configuration
if not all([MT5_CONFIG['login'], MT5_CONFIG['password'], MT5_CONFIG['server']]):
    raise ValueError('MT5 credentials (MT5_LOGIN, MT5_PASSWORD, MT5_SERVER) must be set in environment')

# Risk Management Configuration
RISK_CONFIG = {
    'MAX_RISK_PER_TRADE': 0.02,  # 2% per trade
    'MAX_DAILY_RISK': 0.06,      # 6% per day
    'MAX_OPEN_POSITIONS': 5,
    'MIN_RR_RATIO': 1.5,
    'MAX_DRAWDOWN_STOP': 0.15,   # 15% max drawdown
    'CORRELATION_LIMIT': 0.7,    # Max correlation between positions
}

# Feature Flags
FEATURE_FLAGS = {
    'ENABLE_ML_FILTERING': True,
    'ENABLE_REAL_TIME_ANALYSIS': True,
    'ENABLE_AUTO_EXECUTION': True,
    'ENABLE_POSITION_SIZING': True,
    'ENABLE_CORRELATION_FILTERING': True,
    'DEBUG_MODE': False,
}

# Monitoring and Health Checks
HEALTH_CHECK_CONFIG = {
    'KAFKA_HEALTH_CHECK': True,
    'POSTGRES_HEALTH_CHECK': True,
    'REDIS_HEALTH_CHECK': True,
    'MT5_HEALTH_CHECK': True,
    'HEALTH_CHECK_INTERVAL': 60,  # seconds
}

# ============================================================================
# PRODUCTION OPTIMIZATION CONFIGURATION - Phase 4 Implementation
# ============================================================================

# MT5 Connection Pool Configuration - Auto-scaling 5→10 connections
MT5_CONNECTION_POOL_CONFIG = {
    # Auto-scaling configuration
    'initial_connections': 3,
    'min_connections': 2,
    'max_connections': 10,  # Production: Scale up to 10 connections
    'scale_up_threshold': 0.75,  # Scale up when utilization > 75%
    'scale_down_threshold': 0.25,  # Scale down when utilization < 25%
    'scale_interval': 30,  # seconds between scale decisions
    
    # Connection settings
    'connection_timeout': 10000,
    'health_check_interval': 15,
    'max_idle_time': 300,
    'reconnect_attempts': 3,
    'reconnect_delay': 0.5,
    
    # Load balancing
    'load_balancing_enabled': True,
    'connection_affinity_timeout': 60,
    
    # Resource limits
    'memory_limit_mb': 512,  # Memory limit per connection
    'cpu_threshold': 0.8,    # CPU usage threshold for throttling
    'request_queue_size': 1000,  # Maximum queued requests
}

# Memory-efficient caching with TTL management
CACHE_OPTIMIZATION_CONFIG = {
    'local_cache_max_size': 1000,  # Maximum cache entries
    'cache_ttl_settings': {
        'symbol_info': 300,     # 5 minutes for symbol info
        'tick_data': 1,         # 1 second for tick data
        'account_info': 60,     # 1 minute for account info
        'market_data': 10,      # 10 seconds for market data
        'static_data': 3600,    # 1 hour for static data
    },
    'cache_compression_enabled': True,
    'cache_hit_rate_target': 0.8,  # Target 80% cache hit rate
}

# Process Pool Optimization for CPU-bound operations
PROCESS_POOL_CONFIG = {
    'cpu_cores_detected': os.cpu_count() if hasattr(os, 'cpu_count') else 4,
    'process_pool_size': min(os.cpu_count() - 1, 4) if hasattr(os, 'cpu_count') else 3,
    'thread_pool_size': min(os.cpu_count() * 2, 8) if hasattr(os, 'cpu_count') else 6,
    
    # Execution queue configuration
    'execution_queue_size': 100,
    'batch_processing_enabled': True,
    'batch_size': 5,
    'batch_timeout_ms': 100,
    
    # Performance monitoring
    'pool_utilization_monitoring': True,
    'pool_metrics_interval': 30,  # seconds
}

# Production Environment Configuration
PRODUCTION_ENVIRONMENT_CONFIG = {
    # Environment detection
    'environment': 'production',
    'deployment_type': os.environ.get('DEPLOYMENT_TYPE', 'standalone'),  # standalone, clustered
    
    # Resource quotas
    'max_concurrent_trades': 10,
    'max_daily_trades': 100,
    'max_risk_per_trade': 1.0,  # 1%
    'max_total_risk': 5.0,      # 5% total exposure
    
    # Performance targets
    'target_latency_ms': 100,
    'target_success_rate': 0.999,
    'target_cpk_score': 3.0,
    'above_robust_compliance_rate': 0.95,
    
    # Monitoring and alerting
    'performance_monitoring_enabled': True,
    'alert_thresholds': {
        'latency_ms': 150,
        'error_rate': 0.01,
        'cpu_usage': 0.8,
        'memory_usage': 0.8,
        'connection_pool_utilization': 0.9,
    },
    
    # Graceful degradation
    'graceful_degradation_enabled': True,
    'degradation_triggers': {
        'high_cpu': 0.9,
        'high_memory': 0.9,
        'high_error_rate': 0.05,
    },
}

# Horizontal Scaling Preparation
HORIZONTAL_SCALING_CONFIG = {
    'clustering_enabled': os.environ.get('CLUSTERING_ENABLED', 'false').lower() == 'true',
    'instance_id': os.environ.get('INSTANCE_ID', 'mikrobot-1'),
    'discovery_method': os.environ.get('DISCOVERY_METHOD', 'static'),  # static, kubernetes, consul
    
    # Load balancer configuration
    'load_balancer_algorithm': 'round_robin',  # round_robin, least_conn, ip_hash
    'session_affinity_enabled': True,
    'sticky_session_timeout': 3600,  # 1 hour
    
    # Health check endpoints
    'health_check_path': '/health/',
    'readiness_check_path': '/ready/',
    'metrics_path': '/metrics/',
    
    # Distributed caching
    'distributed_cache_enabled': True,
    'cache_invalidation_strategy': 'time_based',  # time_based, event_based
    
    # Session management
    'distributed_sessions': True,
    'session_replication': True,
}

# Performance Profiling Configuration
PERFORMANCE_PROFILING_CONFIG = {
    'profiling_enabled': os.environ.get('PROFILING_ENABLED', 'false').lower() == 'true',
    'profile_execution_times': True,
    'profile_memory_usage': True,
    'profile_connection_pool': True,
    'profile_cache_performance': True,
    
    # Profiling retention
    'profile_retention_days': 7,
    'detailed_profiling_sample_rate': 0.1,  # Profile 10% of requests
    
    # Performance logging
    'log_slow_operations_ms': 100,
    'log_memory_intensive_operations_mb': 50,
}

# Resource Monitoring Configuration
RESOURCE_MONITORING_CONFIG = {
    'monitoring_interval_seconds': 30,
    'metrics_retention_hours': 24,
    
    # System metrics
    'monitor_cpu_usage': True,
    'monitor_memory_usage': True,
    'monitor_disk_usage': True,
    'monitor_network_io': True,
    
    # Application metrics
    'monitor_request_latency': True,
    'monitor_error_rates': True,
    'monitor_throughput': True,
    'monitor_connection_pool': True,
    'monitor_cache_performance': True,
    
    # Alert configuration
    'metrics_based_alerts': True,
    'alert_cooldown_minutes': 15,
}

# Production Quality Gates
QUALITY_GATES_CONFIG = {
    'enable_quality_gates': True,
    'gate_timeout_ms': 1000,  # Maximum time for all gates
    
    # Quality gate configuration
    'gates': {
        'signal_validation': {'timeout_ms': 50, 'required': True},
        'mcp_analysis': {'timeout_ms': 100, 'required': True},
        'risk_management': {'timeout_ms': 50, 'required': True},
        'mt5_connection': {'timeout_ms': 100, 'required': True},
        'account_validation': {'timeout_ms': 100, 'required': True},
        'trade_execution': {'timeout_ms': 500, 'required': True},
        'database_update': {'timeout_ms': 100, 'required': True},
        'final_validation': {'timeout_ms': 50, 'required': True},
    },
    
    # Quality metrics
    'target_defect_rate': 0.001,  # 0.1% defect rate
    'cpk_score_minimum': 3.0,
    'quality_score_minimum': 0.95,
}

# Feature Toggle Configuration
FEATURE_TOGGLES = {
    'auto_scaling_enabled': True,
    'advanced_caching_enabled': True,
    'process_pooling_enabled': True,
    'batch_processing_enabled': True,
    'horizontal_scaling_ready': True,
    'performance_profiling_enabled': False,  # Enable only for debugging
    'resource_monitoring_enabled': True,
    'graceful_degradation_enabled': True,
}

# Validate production configuration on startup
def validate_production_config():
    """Validate production configuration is properly set"""
    required_configs = [
        'MT5_CONNECTION_POOL_CONFIG',
        'CACHE_OPTIMIZATION_CONFIG', 
        'PROCESS_POOL_CONFIG',
        'PRODUCTION_ENVIRONMENT_CONFIG',
    ]
    
    validation_errors = []
    
    # Validate MT5 connection pool
    pool_config = MT5_CONNECTION_POOL_CONFIG
    if pool_config['max_connections'] < pool_config['min_connections']:
        validation_errors.append("max_connections must be >= min_connections")
    
    if pool_config['scale_up_threshold'] <= pool_config['scale_down_threshold']:
        validation_errors.append("scale_up_threshold must be > scale_down_threshold")
    
    # Validate process pool
    process_config = PROCESS_POOL_CONFIG
    if process_config['process_pool_size'] < 1:
        validation_errors.append("process_pool_size must be >= 1")
    
    if process_config['thread_pool_size'] < 1:
        validation_errors.append("thread_pool_size must be >= 1")
    
    # Validate environment
    env_config = PRODUCTION_ENVIRONMENT_CONFIG
    if env_config['target_success_rate'] < 0.9:
        validation_errors.append("target_success_rate should be >= 0.9 for production")
    
    if env_config['target_latency_ms'] > 1000:
        validation_errors.append("target_latency_ms should be <= 1000ms for production")
    
    if validation_errors:
        raise ValueError(f"Production configuration validation failed: {'; '.join(validation_errors)}")

# Run validation if not in debug mode
if not DEBUG:
    validate_production_config()