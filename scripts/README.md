# MikroBot Scripts Directory

## Directory Structure

### `/development/`
Development and testing scripts for MikroBot system:
- `debug_*.py` - Debug utilities and monitoring tools
- `simple_*.py` - Simple test and validation scripts  
- `get_chat_id.py` - Telegram chat ID utility
- `make_superuser.py` - Django admin user creation
- `dodd_validation_test.py` - DoDD quality validation
- `validate_trading_factory.py` - Factory validation suite

### `/production/`
Production deployment and system management scripts:
- `start_*.py` - System startup scripts
- `create_kafka_topics.py` - Kafka infrastructure setup
- `mcp_agent.py` - MCP trading agent
- Production automation and monitoring

## Usage

### Development Environment
```bash
cd scripts/development
python debug_server.py        # Debug Django server
python simple_mt5_trade.py    # Test MT5 connection
python validate_trading_factory.py  # Quality validation
```

### Production Environment  
```bash
cd scripts/production
python create_kafka_topics.py    # Setup Kafka infrastructure
python start_mikrobot_system.py  # Start full system
python mcp_agent.py              # Launch MCP agent
```

## Safety
- Development scripts are safe for testing
- Production scripts require careful configuration
- Always test in development environment first