# 🚀 MikroBot Deployment Guide

**Above Robust™ Production Deployment | 99.9% Uptime Target**

## ⚡ Quick Deployment (1 Command)

**For immediate production deployment:**
```bash
deploy_production.bat
```

This automatically:
- ✅ Sets up production environment
- ✅ Builds all Docker containers  
- ✅ Starts unified infrastructure stack
- ✅ Validates service health
- ✅ Displays access URLs

**System will be available at:** `http://localhost`

## 📋 Prerequisites

### System Requirements
- **OS**: Windows 10/11 or Windows Server
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 20GB free space
- **Network**: Stable internet for Docker images

### Required Software
1. **Docker Desktop** (latest version)
   - Download: https://www.docker.com/products/docker-desktop
   - Ensure Docker is running before deployment

2. **Python 3.9+** (optional, for development)
3. **Node.js 18+** (optional, for frontend development)

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                Production Architecture                   │
│                                                         │
│ Internet → Nginx:80 → Frontend:3000 (React)            │
│                   ↓                                     │
│                   → Backend:8000 (Django + WebSocket)  │
│                   → Kafka Bridge:5000 (U-Cell 2)       │
│                                                         │
│ Infrastructure: Redis:6379, Kafka:9092, Zookeeper:2181│
│ Monitoring: Grafana:3001, Prometheus:9090              │
└─────────────────────────────────────────────────────────┘
```

### Service Port Mapping
| Service | Internal | External | Description |
|---------|----------|----------|-------------|
| Nginx | 80/443 | 80/443 | Reverse proxy |
| Django Backend | 8000 | - | API + WebSocket |
| React Frontend | 3000 | - | SPA (via Nginx) |
| Kafka Bridge | 5000 | - | Signal processing |
| Redis | 6379 | 6379 | WebSocket channel layer |
| Kafka | 9092 | 9092 | Message queue |
| Grafana | 3000 | 3001 | Monitoring |
| Prometheus | 9090 | 9090 | Metrics |

## 🔧 Manual Deployment Steps

### Step 1: Environment Setup
```bash
# Copy production environment template
copy .env.production .env

# Configure critical settings
notepad .env
```

**Critical Environment Variables:**
```ini
# Production security
DEBUG=False
SECRET_KEY=your-secure-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1,your-domain.com

# Database
DATABASE_URL=sqlite:///db.sqlite3

# Kafka configuration
KAFKA_BOOTSTRAP_SERVERS=kafka:9092
KAFKA_TOPIC_PREFIX=mikrobot

# Redis configuration
REDIS_URL=redis://redis:6379/0

# MT5 integration
MT5_LOGIN=your-account
MT5_PASSWORD=your-password
MT5_SERVER=your-server
```

### Step 2: Infrastructure Startup
```bash
# Clean previous deployment
docker-compose -f docker-compose.unified.yml down --remove-orphans

# Build containers with latest changes
docker-compose -f docker-compose.unified.yml build --no-cache

# Start all services
docker-compose -f docker-compose.unified.yml up -d
```

### Step 3: Service Validation
```bash
# Wait for services to initialize (60-90 seconds)
timeout /t 60

# Check service health
check_system_health.bat

# View service status
docker-compose -f docker-compose.unified.yml ps
```

## 🌐 Access URLs

After successful deployment:

| Service | URL | Credentials |
|---------|-----|-------------|
| **Main Application** | http://localhost | - |
| **Django Admin** | http://localhost/admin/ | Create superuser |
| **API Documentation** | http://localhost/api/ | - |
| **Grafana Monitoring** | http://localhost:3001 | admin / mikrobot_admin |
| **Prometheus Metrics** | http://localhost:9090 | - |
| **Kafka Bridge Health** | http://localhost:5000/health | - |

## 📊 Health Monitoring

### Automated Health Checks
```bash
# Complete system health check
check_system_health.bat

# Service-specific logs
docker-compose -f docker-compose.unified.yml logs [service-name]

# Real-time monitoring
docker-compose -f docker-compose.unified.yml logs -f
```

### Above Robust™ Quality Metrics
- **Target Uptime**: 99.9% (8.7 hours/year downtime)
- **API Response Time**: <200ms average
- **Signal Processing**: <100ms latency
- **U-Cell Cp/Cpk**: ≥3.0 (monitored in Grafana)

## 🛑 Shutdown & Maintenance

### Graceful Shutdown
```bash
# Recommended: Graceful shutdown with backup
stop_production.bat

# Emergency shutdown (unresponsive system)
stop_production.bat --emergency
```

### Service Management
```bash
# Stop specific service
docker-compose -f docker-compose.unified.yml stop [service-name]

# Restart specific service
docker-compose -f docker-compose.unified.yml restart [service-name]

# Update and restart
docker-compose -f docker-compose.unified.yml pull [service-name]
docker-compose -f docker-compose.unified.yml up -d [service-name]
```

## 🔄 Backup & Recovery

### Automated Backups
Shutdown script creates automatic backups:
- Database: `backups/db_backup_TIMESTAMP.sqlite3`
- Configuration: `.env_backup_TIMESTAMP`
- Logs: `logs/shutdown_logs.txt`

### Manual Backup
```bash
# Create manual backup
mkdir backups
copy db.sqlite3 backups\manual_backup_%DATE%.sqlite3
copy .env backups\env_backup_%DATE%
```

### Disaster Recovery
```bash
# Restore from backup
copy backups\db_backup_TIMESTAMP.sqlite3 db.sqlite3

# Clean restart
docker-compose -f docker-compose.unified.yml down -v
docker-compose -f docker-compose.unified.yml up -d
```

## 🔐 Security Configuration

### Production Security Checklist
- [ ] Change default Grafana password (`admin / mikrobot_admin`)
- [ ] Set strong `SECRET_KEY` in `.env`
- [ ] Configure SSL certificates for HTTPS
- [ ] Restrict network access with firewall rules
- [ ] Regular security updates for base images
- [ ] Monitor access logs in Grafana

### SSL/HTTPS Setup (Production)
For production HTTPS, update:
- `nginx/default.conf` (HTTPS server block)
- `docker-compose.unified.yml` (SSL certificate volumes)

## 📈 Performance Optimization

### Resource Scaling
```bash
# Scale backend services
docker-compose -f docker-compose.unified.yml up -d --scale backend=3

# Monitor resource usage
docker stats --no-stream
```

### Database Optimization (Production)
```bash
# PostgreSQL for production (recommended)
# Update .env with PostgreSQL connection:
# DATABASE_URL=postgresql://user:pass@postgres:5432/mikrobot
```

## 🎯 Trading System Integration

### MT5 EA Configuration
Set in your MetaTrader 5 EA:
```cpp
string webhook_url = "http://localhost:5000/webhook/mt5";
int timeout_ms = 5000;
```

### Signal Testing
```bash
# Test complete signal pipeline
curl -X POST -H "Content-Type: application/json" \
  -d '{"symbol":"EURUSD","action":"BUY","confidence":0.85}' \
  http://localhost:5000/webhook/mt5

# Expected: Signal processed through U-Cells 2→3→4→5
```

## 📞 Support & Troubleshooting

### Log Locations
- **Application**: `docker-compose logs [service-name]`
- **Nginx**: Inside container `/var/log/nginx/`
- **System**: Windows Event Viewer → Docker Desktop

### Common Issues & Solutions
1. **Port conflicts**: Check `netstat -ano | findstr :80`
2. **Memory issues**: Increase Docker memory limit
3. **Database errors**: `docker-compose exec backend python manage.py migrate`
4. **WebSocket failures**: Check Redis connection

### Performance Monitoring
- **Grafana**: http://localhost:3001 (comprehensive dashboards)
- **Prometheus**: http://localhost:9090 (raw metrics)
- **Health Scripts**: `check_system_health.bat`

---

**🏆 MikroBot Above Robust™ Deployment Excellence**

*Single-command deployment with enterprise-grade monitoring and 99.9% uptime target. Session #14 success: BTCUSD +$21.57 profit validated.*