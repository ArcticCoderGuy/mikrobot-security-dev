# MikroBot Production Deployment Guide
## Above Robust™ 99.9% Uptime Trading System

### 🚀 Quick Start - Single Command Deployment

**For immediate deployment, simply run:**
```bash
deploy_production.bat
```

This will automatically:
- Set up production environment
- Build all Docker containers
- Start the unified infrastructure stack
- Validate service health
- Display access URLs

---

## 📋 Prerequisites

### System Requirements
- **OS**: Windows 10/11 or Windows Server
- **RAM**: Minimum 8GB, Recommended 16GB
- **Storage**: 20GB free space for containers and data
- **Network**: Stable internet connection for Docker images

### Required Software
1. **Docker Desktop** (Latest version)
   - Download: https://www.docker.com/products/docker-desktop
   - Ensure Docker is running before deployment

2. **Python 3.9+** (Optional, for advanced features)
   - Download: https://www.python.org/downloads/
   - Required for intelligent deployment scripts

---

## 🏗️ Infrastructure Architecture

### Service Overview
```
┌─────────────────────────────────────────────────────────────┐
│                    Production Architecture                   │
│                                                             │
│  Internet → Nginx:80 → Frontend:3000 (React)               │
│                    ↓                                        │
│                    → Backend:8000 (Django + WebSocket)     │
│                    → Kafka Bridge:5000 (U-Cell 2)          │
│                                                             │
│  Infrastructure:   Redis:6379, Kafka:9092, Zookeeper:2181 │
│  Monitoring:       Grafana:3001, Prometheus:9090           │
└─────────────────────────────────────────────────────────────┘
```

### Port Mapping
| Service | Internal Port | External Port | Description |
|---------|---------------|---------------|-------------|
| Nginx | 80/443 | 80/443 | Main reverse proxy |
| React Frontend | 3000 | - | SPA (served through Nginx) |
| Django Backend | 8000 | - | API + WebSocket server |
| Kafka Bridge | 5000 | - | Signal processing (U-Cell 2) |
| Redis | 6379 | 6379 | Channel layer for WebSocket |
| Kafka | 9092 | 9092 | Message queue |
| Zookeeper | 2181 | 2181 | Kafka coordination |
| Grafana | 3000 | 3001 | Monitoring dashboard |
| Prometheus | 9090 | 9090 | Metrics collection |

---

## 🔧 Manual Deployment Steps

### Step 1: Environment Setup
```bash
# Copy production environment
copy .env.production .env

# Review and adjust settings if needed
notepad .env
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

### Step 3: Health Validation
```bash
# Wait for services to initialize (60-90 seconds)
timeout /t 60

# Check service health
check_system_health.bat
```

---

## 🌐 Access URLs

After successful deployment, access the system via:

| Service | URL | Credentials |
|---------|-----|-------------|
| **Main Application** | http://localhost | - |
| **Django Admin** | http://localhost/admin/ | Create superuser |
| **Grafana Monitoring** | http://localhost:3001 | admin / mikrobot_admin |
| **Prometheus Metrics** | http://localhost:9090 | - |
| **API Documentation** | http://localhost/api/ | - |
| **Kafka Bridge Health** | http://localhost:5000/health | - |

---

## 📊 Monitoring and Health Checks

### Automated Health Monitoring
The system includes comprehensive health monitoring:

```bash
# Run complete system health check
check_system_health.bat

# View service logs
docker-compose -f docker-compose.unified.yml logs [service-name]

# Monitor real-time logs
docker-compose -f docker-compose.unified.yml logs -f
```

### Above Robust™ Quality Metrics
- **Target Uptime**: 99.9% (8.7 hours/year downtime)
- **API Response Time**: <200ms target
- **Signal Processing**: <10ms latency
- **U-Cell Cp/Cpk**: ≥3.0 (monitored in Grafana)

---

## 🛑 Shutdown and Maintenance

### Graceful Shutdown
```bash
# Recommended: Graceful shutdown with data backup
stop_production.bat

# Emergency shutdown (if system is unresponsive)
stop_production.bat --emergency
```

### Maintenance Mode
```bash
# Stop specific service for maintenance
docker-compose -f docker-compose.unified.yml stop [service-name]

# Restart specific service
docker-compose -f docker-compose.unified.yml restart [service-name]

# Update and restart
docker-compose -f docker-compose.unified.yml pull [service-name]
docker-compose -f docker-compose.unified.yml up -d [service-name]
```

---

## 🚨 Troubleshooting

### Common Issues

#### 1. Port Conflicts
**Symptom**: Services fail to start with port binding errors
**Solution**:
```bash
# Check what's using the ports
netstat -ano | findstr :80
netstat -ano | findstr :8000

# Stop conflicting services or change ports in docker-compose.unified.yml
```

#### 2. Docker Out of Memory
**Symptom**: Containers randomly stopping
**Solution**:
```bash
# Increase Docker memory limit in Docker Desktop settings
# Or clean up Docker resources
docker system prune -a
docker volume prune
```

#### 3. Database Connection Issues
**Symptom**: Backend fails to start with database errors
**Solution**:
```bash
# Reset database
docker-compose -f docker-compose.unified.yml exec backend python manage.py migrate
docker-compose -f docker-compose.unified.yml restart backend
```

#### 4. WebSocket Connection Failed
**Symptom**: Real-time updates not working in frontend
**Solution**:
```bash
# Check Redis connection
docker-compose -f docker-compose.unified.yml logs redis

# Restart WebSocket services
docker-compose -f docker-compose.unified.yml restart backend
```

### Advanced Diagnostics
```bash
# View detailed container information
docker-compose -f docker-compose.unified.yml ps
docker inspect [container-name]

# Access container shell for debugging
docker-compose -f docker-compose.unified.yml exec [service-name] sh

# Check resource usage
docker stats
```

---

## 🔄 Backup and Recovery

### Automated Backups
The shutdown script automatically creates backups:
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

---

## 🔐 Security Considerations

### Production Security Checklist
- [ ] Change default Grafana password
- [ ] Set strong SECRET_KEY in .env
- [ ] Configure SSL certificates for HTTPS (production)
- [ ] Restrict network access with firewall rules
- [ ] Regular security updates for base images
- [ ] Monitor access logs in Grafana

### SSL/HTTPS Setup (Optional)
For production HTTPS, uncomment the SSL sections in:
- `nginx/default.conf` (HTTPS server block)
- `docker-compose.unified.yml` (SSL certificate volumes)

---

## 📈 Performance Optimization

### Resource Scaling
```bash
# Scale specific services
docker-compose -f docker-compose.unified.yml up -d --scale backend=3

# Monitor resource usage
docker stats --no-stream
```

### Database Optimization
```bash
# For production, consider PostgreSQL
# Update DATABASE_URL in .env.production
# DATABASE_URL=postgresql://user:pass@postgres:5432/mikrobot
```

---

## 🎯 Integration with Trading Systems

### MT5 EA Configuration
Set the following in your MetaTrader 5 EA:
```cpp
string webhook_url = "http://localhost:5000/webhook/mt5";
```

### Signal Testing
```bash
# Test signal processing pipeline
curl -X POST -H "Content-Type: application/json" -d "{\"symbol\":\"EURUSD\",\"action\":\"BUY\",\"confidence\":0.85}" http://localhost:5000/webhook/mt5
```

---

## 📞 Support and Maintenance

### Log Locations
- **Application Logs**: View via `docker-compose logs`
- **Nginx Logs**: Inside nginx container `/var/log/nginx/`
- **System Logs**: Windows Event Viewer for Docker Desktop

### Performance Monitoring
- **Grafana**: http://localhost:3001 (comprehensive dashboards)
- **Prometheus**: http://localhost:9090 (raw metrics)
- **Health Checks**: `check_system_health.bat`

---

**🏆 MikroBot Above Robust™ Trading System - Production Ready**  
**Version**: 2.0 | **Last Updated**: 2025-01-26  
**DevOps Excellence**: Single Command Deployment with 99.9% Uptime Target