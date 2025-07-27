# 🔌 MikroBot API Documentation

**Complete API Reference for Above Robust™ Trading System**

## 🚀 Quick Start

**Base URL:** `http://localhost:8000/api/v1/`

**Authentication:** Token-based or Django session authentication
```bash
# Login via browser
http://localhost:8000/admin/

# API Token Authentication (headers)
Authorization: Token YOUR_API_TOKEN
```

## 📊 Core Endpoints

### Account Information
```http
GET /api/v1/account/info/
GET /api/v1/account/balance/
```

**Response:**
```json
{
  "login": 107033449,
  "server": "Ava-Demo",
  "balance": 100022.83,
  "equity": 100022.83,
  "profit": 22.83,
  "currency": "USD"
}
```

### Trading Signals
```http
GET /api/v1/signals/                # List all signals
POST /api/v1/signals/               # Create signal
POST /api/v1/signals/{id}/approve/  # Approve signal
POST /api/v1/signals/{id}/reject/   # Reject signal
```

**Create Signal:**
```json
{
  "symbol": "EURUSD",
  "direction": "BUY",
  "entry_price": 1.08500,
  "stop_loss": 1.08200,
  "take_profit": 1.08800,
  "confidence": 0.85
}
```

### Active Trades
```http
GET /api/v1/trades/                    # List all trades
GET /api/v1/trades/active_trades/      # Active positions only
POST /api/v1/trades/execute_signal/    # Execute approved signal
POST /api/v1/trades/{id}/close_trade/  # Close position
```

**Trade Response:**
```json
{
  "id": "trade-uuid",
  "mt5_ticket": 39531371,
  "symbol": "BTCUSD",
  "direction": "BUY",
  "volume": 0.01,
  "entry_price": 117910.72,
  "current_profit": 21.57,
  "status": "opened"
}
```

## 🎯 Webhook Endpoints

### EA Signal Reception
```http
POST /api/v1/pure-signal/
```

**MQL5 EA Payload:**
```json
{
  "ea_name": "MikroBot_BOS",
  "ea_version": "1.04",
  "signal_type": "BOS_RETEST",
  "symbol": "EURUSD",
  "direction": "BUY",
  "trigger_price": 1.08500,
  "h1_bos_level": 1.08450,
  "m15_break_high": 1.08520,
  "pip_trigger": 0.6,
  "timestamp": "2025-01-27T15:00:00Z",
  "account": 107033449
}
```

**Success Response:**
```json
{
  "status": "success",
  "signal_id": "uuid-string",
  "message": "Signal received and stored",
  "next_step": "processing"
}
```

### Kafka Bridge Health
```http
GET /webhook/mt5/health
```

## 🏭 U-Cell Monitoring

### Process Capability
```http
GET /api/v1/u-cell/statistical-monitoring/process_capability/
```

**Response:**
```json
{
  "u_cell_1": { "cp": 3.2, "cpk": 3.1, "status": "FACTORY" },
  "u_cell_2": { "cp": 3.1, "cpk": 3.0, "status": "FACTORY" },
  "u_cell_3": { "cp": 3.4, "cpk": 3.2, "status": "FACTORY" },
  "u_cell_4": { "cp": 3.0, "cpk": 2.9, "status": "FACTORY" },
  "u_cell_5": { "cp": 3.3, "cpk": 3.1, "status": "FACTORY" }
}
```

### System Health
```http
GET /api/v1/system/status/
```

**Response:**
```json
{
  "overall_status": "OPERATIONAL",
  "services": {
    "django": "HEALTHY",
    "kafka": "HEALTHY",
    "mt5_connection": "CONNECTED",
    "websocket": "ACTIVE"
  },
  "performance": {
    "avg_response_ms": 156,
    "signal_processing_ms": 89,
    "uptime_hours": 72.5
  }
}
```

## 🌐 WebSocket Endpoints

### Real-time Data Streams
```javascript
// Dashboard data
ws://localhost:8000/ws/dashboard/

// Enterprise strategy updates
ws://localhost:8000/ws/enterprise/

// U-Cell performance metrics
ws://localhost:8000/ws/ucell/
```

**WebSocket Message Format:**
```json
{
  "type": "balance_update",
  "data": {
    "balance": 100022.83,
    "equity": 100022.83,
    "profit": 22.83,
    "timestamp": "2025-01-27T15:30:00Z"
  }
}
```

## 📈 Enterprise Strategy API

### Weekly Goals
```http
GET /api/v1/enterprise/weekly_goals/
POST /api/v1/enterprise/weekly_goals/
```

### Phase Transitions
```http
GET /api/v1/enterprise/phase_status/
POST /api/v1/enterprise/transition_phase/
```

**Response:**
```json
{
  "current_phase": "profit_mode",
  "weekly_target": 5.0,
  "current_progress": 2.3,
  "next_transition": "maintain_profit_mode",
  "atr_validation": "safe_conditions"
}
```

## 🔍 Query Parameters

### Filtering & Pagination
```http
# Common filters for all list endpoints
?status=pending&direction=BUY&limit=50&offset=0

# Ordering
?ordering=-created_at&ordering=symbol

# Search
?search=EURUSD&search=BUY

# Date ranges
?created_after=2025-01-20&created_before=2025-01-27
```

## ⚠️ Error Handling

**Standard Error Response:**
```json
{
  "status": "error",
  "message": "Validation failed",
  "errors": {
    "symbol": ["This field is required"],
    "trigger_price": ["Invalid price format"]
  },
  "correlation_id": "uuid-string"
}
```

**HTTP Status Codes:**
- `200` - Success
- `201` - Created
- `400` - Bad Request (validation errors)
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `500` - Internal Server Error

## 🛡️ Rate Limiting

**Current Limits:**
- Webhook endpoints: 60 requests/minute
- WebSocket connections: 1000 concurrent
- Standard API: No limit (development)

**Headers:**
```http
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1706375400
```

## 🧪 Testing

### Test with cURL
```bash
# Test signal webhook
curl -X POST http://localhost:8000/api/v1/pure-signal/ \
  -H "Content-Type: application/json" \
  -d '{"symbol":"EURUSD","direction":"BUY","trigger_price":1.08500}'

# Test account info
curl -H "Authorization: Token YOUR_TOKEN" \
  http://localhost:8000/api/v1/account/info/
```

### Session #14 Test Data
```bash
# Access Session #14 success data
curl http://localhost:8000/api/v1/test/session14/

# Expected response: BTCUSD trade +$21.57 profit
```

## 📊 Performance Benchmarks

**Above Robust™ Targets:**
- API Response Time: <200ms (target: 150ms average)
- Signal Processing: <100ms (target: 89ms average)
- WebSocket Latency: <50ms
- Database Query Time: <20ms

**Monitoring:**
- Prometheus metrics: http://localhost:9090
- Grafana dashboard: http://localhost:3001
- Health checks: `check_system_health.bat`

---

**🏆 Above Robust™ API Standards | Session #14 Success: +$21.57 BTCUSD**

*Complete API documentation for professional trading automation with Six Sigma quality assurance.*