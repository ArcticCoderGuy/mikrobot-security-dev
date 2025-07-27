# 🚀 Kafka Setup for Windows - MikroBot Trading System

## 📋 Quick Setup Guide (15 minutes to trading!)

### 1. Download Kafka

1. Go to: https://kafka.apache.org/downloads
2. Download: **kafka_2.13-3.6.1.tgz** (latest stable)
3. Extract to: `C:\kafka`

### 2. Configure Kafka for Windows

Create `C:\kafka\config\zookeeper.properties`:
```properties
dataDir=C:/kafka/zookeeper-data
clientPort=2181
maxClientCnxns=0
```

Create `C:\kafka\config\server.properties`:
```properties
broker.id=0
listeners=PLAINTEXT://localhost:9092
log.dirs=C:/kafka/kafka-logs
zookeeper.connect=localhost:2181
```

### 3. Start Kafka (2 terminals needed)

**Terminal 1 - Start Zookeeper:**
```bash
cd C:\kafka
.\bin\windows\zookeeper-server-start.bat .\config\zookeeper.properties
```

**Terminal 2 - Start Kafka:**
```bash
cd C:\kafka
.\bin\windows\kafka-server-start.bat .\config\server.properties
```

### 4. Create MikroBot Topics

**Terminal 3 - Create topics:**
```bash
cd C:\kafka\bin\windows

# Create all required topics
kafka-topics.bat --create --topic mikrobot.signals.raw --bootstrap-server localhost:9092 --replication-factor 1 --partitions 1
kafka-topics.bat --create --topic mikrobot.signals.execute --bootstrap-server localhost:9092 --replication-factor 1 --partitions 1
kafka-topics.bat --create --topic mikrobot.signals.analyze --bootstrap-server localhost:9092 --replication-factor 1 --partitions 1
kafka-topics.bat --create --topic mikrobot.signals.queue --bootstrap-server localhost:9092 --replication-factor 1 --partitions 1
kafka-topics.bat --create --topic mikrobot.signals.rejected --bootstrap-server localhost:9092 --replication-factor 1 --partitions 1

# Verify topics
kafka-topics.bat --list --bootstrap-server localhost:9092
```

### 5. Test Kafka

**Producer test:**
```bash
kafka-console-producer.bat --topic mikrobot.signals.raw --bootstrap-server localhost:9092
> {"symbol": "EURUSD", "action": "BUY", "confidence": 0.85}
```

**Consumer test (new terminal):**
```bash
kafka-console-consumer.bat --topic mikrobot.signals.raw --from-beginning --bootstrap-server localhost:9092
```

## 🎯 That's it! Kafka is ready for MikroBot!

### Quick Health Check:
- ✅ Zookeeper running on port 2181
- ✅ Kafka running on port 9092
- ✅ 5 topics created
- ✅ Can send/receive messages

### Next: Install Python Kafka library
```bash
pip install kafka-python
```

## 🚨 Common Windows Issues:

1. **"The system cannot find the path"**
   - Use forward slashes in paths: `C:/kafka` not `C:\kafka`

2. **"Address already in use"**
   - Kill existing processes: `netstat -ano | findstr :9092`

3. **"Cannot allocate memory"**
   - Edit `kafka-server-start.bat`, reduce heap: `-Xmx512M -Xms512M`

## 📊 Monitoring Commands:

```bash
# List topics
kafka-topics.bat --list --bootstrap-server localhost:9092

# Check topic details
kafka-topics.bat --describe --topic mikrobot.signals.raw --bootstrap-server localhost:9092

# Monitor messages
kafka-console-consumer.bat --topic mikrobot.signals.raw --bootstrap-server localhost:9092
```

Ready to trade! 🚀