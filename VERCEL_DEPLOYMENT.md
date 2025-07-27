# MikroBot Vercel Deployment Guide

## 🚀 Quick Deployment Steps

### 1. Prepare Project for Vercel

The project has been configured with Vercel-compatible files:

- ✅ `requirements-vercel.txt` - Minimal dependencies without C extensions
- ✅ `vercel.json` - Deployment configuration
- ✅ `settings_vercel.py` - Serverless-compatible Django settings
- ✅ `.vercelignore` - Exclude unnecessary files

### 2. Deploy to Vercel

1. **Connect GitHub Repository**:
   ```bash
   # In Vercel dashboard, import from GitHub:
   # https://github.com/ArcticCoderGuy/mikrobot-security-dev
   ```

2. **Configure Environment Variables**:
   ```
   SECRET_KEY=your-secret-key-here
   DEBUG=False
   ALLOWED_HOSTS=.vercel.app
   ```

3. **Deploy**:
   - Vercel will automatically detect Django and build both backend and frontend
   - Build command: `python manage_vercel.py collectstatic --noinput && cd frontend && npm run build`

### 3. Limitations on Vercel

#### ❌ **Not Available (Serverless Limitations)**:
- Kafka message queues (confluent-kafka)
- Real-time WebSocket connections (channels/daphne)
- Background tasks (celery/redis)
- MetaTrader5 integration (Windows-specific)
- PostgreSQL (use SQLite instead)
- File system persistence

#### ✅ **Available Features**:
- REST API endpoints
- Django admin interface
- Signal reception and storage
- Static React frontend
- Basic authentication
- SQLite database

### 4. Alternative Architecture for Vercel

```
MT5 EA → Vercel API → SQLite Database
                ↓
          React Frontend (Static)
```

**Recommended Flow**:
1. MT5 EA sends signals to Vercel API endpoints
2. Signals stored in SQLite database
3. React frontend displays stored signals (no real-time updates)
4. Manual trading execution through web interface

### 5. Full-Featured Alternative

For complete MikroBot functionality with Kafka, WebSockets, and real-time trading:

**Recommended Platforms**:
- **Railway.app** - Full Docker support
- **Render.com** - WebSocket and background tasks
- **DigitalOcean App Platform** - Complete infrastructure
- **AWS/Azure/GCP** - Full cloud deployment

### 6. Vercel API Endpoints

Once deployed, available endpoints:
```
https://your-app.vercel.app/api/v1/pure-signal/  # Signal reception
https://your-app.vercel.app/admin/               # Django admin
https://your-app.vercel.app/                     # React frontend
```

### 7. Quick Test

After deployment:
```bash
curl -X POST https://your-app.vercel.app/api/v1/pure-signal/ \
  -H "Content-Type: application/json" \
  -d '{"symbol":"EURUSD","direction":"BUY","confidence":0.85}'
```

## 📊 Deployment Decision

**For Demo/Testing**: Vercel is perfect for showcasing the UI and basic API functionality.

**For Production Trading**: Use Docker-based deployment on Railway/Render for full Kafka infrastructure and real-time capabilities.