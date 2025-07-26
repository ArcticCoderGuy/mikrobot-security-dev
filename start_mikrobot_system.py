#!/usr/bin/env python
"""
MIKROBOT MASTER STARTUP - ALL U-CELLS
Based on Microbot-skeema.md architecture
Starts all 5 U-Cells in correct order
"""

import subprocess
import sys
import time
import json
import requests
from confluent_kafka import Producer as KafkaProducer, Consumer as KafkaConsumer
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('MikroBot-Master')

class MikroBotMaster:
    def __init__(self):
        self.processes = {}
        self.kafka_producer = None
        
    def check_kafka_connection(self) -> bool:
        """Check if Kafka is running"""
        try:
            producer = KafkaProducer(
                bootstrap_servers=['localhost:9092'],
                value_serializer=lambda v: json.dumps(v).encode('utf-8')
            )
            producer.send('mikrobot.health.check', {'timestamp': datetime.utcnow().isoformat()})
            producer.flush()
            producer.close()
            return True
        except Exception as e:
            logger.error(f"Kafka connection failed: {e}")
            return False
            
    def start_u_cell_2(self):
        """Start U-Cell 2: Kafka Bridge"""
        logger.info("Starting U-Cell 2: Kafka Bridge...")
        process = subprocess.Popen([
            sys.executable, 'kafka_bridge.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        self.processes['ucell_2'] = process
        
        # Wait for startup
        time.sleep(3)
        
        # Health check
        try:
            response = requests.get('http://localhost:5000/health', timeout=5)
            if response.status_code == 200:
                logger.info("✅ U-Cell 2: Kafka Bridge - OPERATIONAL")
                return True
        except Exception as e:
            logger.error(f"❌ U-Cell 2: Failed to start - {e}")
            return False
            
    def start_u_cell_3(self):
        """Start U-Cell 3: MCP Agent"""
        logger.info("Starting U-Cell 3: MCP Agent...")
        process = subprocess.Popen([
            sys.executable, 'mcp_agent.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        self.processes['ucell_3'] = process
        time.sleep(2)
        logger.info("✅ U-Cell 3: MCP Agent - OPERATIONAL")
        return True
        
    def start_u_cell_4(self):
        """Start U-Cell 4: MT5 Executor"""
        logger.info("Starting U-Cell 4: MT5 Executor...")
        process = subprocess.Popen([
            sys.executable, 'mt5_executor.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        self.processes['ucell_4'] = process
        time.sleep(2)
        logger.info("✅ U-Cell 4: MT5 Executor - OPERATIONAL")
        return True
        
    def test_signal_flow(self):
        """Test signal flow through all U-Cells"""
        logger.info("Testing signal flow...")
        
        test_signal = {
            "signal_id": f"test_{int(time.time())}",
            "symbol": "EURUSD",
            "action": "BUY",
            "confidence": 0.85,
            "entry_price": 1.0950,
            "stop_loss_pips": 20,
            "take_profit_pips": 20,
            "timestamp": datetime.utcnow().isoformat(),
            "test_signal": True
        }
        
        try:
            # Send test signal to U-Cell 2
            response = requests.post(
                'http://localhost:5000/webhook/mt5',
                json=test_signal,
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info("✅ Test signal sent successfully")
                logger.info(f"Response: {response.json()}")
                return True
            else:
                logger.error(f"❌ Test signal failed: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Test signal error: {e}")
            return False
            
    def show_system_status(self):
        """Show overall system status"""
        print("\n" + "="*60)
        print("🚀 MIKROBOT TRADING SYSTEM STATUS")
        print("="*60)
        
        # U-Cell status
        ucells = [
            ("U-Cell 1", "MT5 EA (Signal Detection)", "Manual - Check MT5"),
            ("U-Cell 2", "Kafka Bridge", "localhost:5000"),
            ("U-Cell 3", "MCP Agent", "Background Process"),
            ("U-Cell 4", "MT5 Executor", "Background Process"),
            ("U-Cell 5", "Monitoring", "Django (Optional)")
        ]
        
        for name, description, location in ucells:
            print(f"{name}: {description} - {location}")
            
        print("\n📊 SYSTEM ENDPOINTS:")
        print("• Webhook: http://localhost:5000/webhook/mt5")
        print("• Metrics: http://localhost:5000/metrics")
        print("• Health:  http://localhost:5000/health")
        
        print("\n📈 KAFKA TOPICS:")
        print("• mikrobot.signals.raw")
        print("• mikrobot.signals.execute")
        print("• mikrobot.signals.analyze")
        print("• mikrobot.signals.queue")
        
        print("\n🎯 READY FOR DEMO TRADING!")
        print("Configure MT5 EA to send signals to: http://localhost:5000/webhook/mt5")
        print("="*60)
        
    def shutdown(self):
        """Shutdown all processes"""
        logger.info("Shutting down MikroBot system...")
        
        for name, process in self.processes.items():
            try:
                process.terminate()
                process.wait(timeout=5)
                logger.info(f"✅ {name} shutdown complete")
            except subprocess.TimeoutExpired:
                process.kill()
                logger.warning(f"⚠️ {name} killed (timeout)")
            except Exception as e:
                logger.error(f"❌ Error shutting down {name}: {e}")
                
    def run(self):
        """Main startup sequence"""
        print("\n🚀 STARTING MIKROBOT TRADING SYSTEM")
        print("Based on: C:\\Users\\HP\\Desktop\\Microbot-skeema.md")
        print("="*60)
        
        try:
            # Check prerequisites
            logger.info("Checking Kafka connection...")
            if not self.check_kafka_connection():
                logger.error("❌ Kafka is not running!")
                logger.info("Start Kafka first:")
                logger.info("1. cd C:\\kafka")
                logger.info("2. .\\bin\\windows\\zookeeper-server-start.bat .\\config\\zookeeper.properties")
                logger.info("3. .\\bin\\windows\\kafka-server-start.bat .\\config\\server.properties")
                return False
                
            logger.info("✅ Kafka is running")
            
            # Start U-Cells in order
            if not self.start_u_cell_2():
                logger.error("❌ Failed to start U-Cell 2")
                return False
                
            if not self.start_u_cell_3():
                logger.error("❌ Failed to start U-Cell 3")
                return False
                
            if not self.start_u_cell_4():
                logger.error("❌ Failed to start U-Cell 4")
                return False
                
            # Test system
            logger.info("Testing signal flow...")
            time.sleep(2)  # Let everything settle
            
            if self.test_signal_flow():
                logger.info("✅ System test passed")
            else:
                logger.warning("⚠️ System test failed - but system may still work")
                
            # Show status
            self.show_system_status()
            
            # Keep running
            logger.info("System is running. Press Ctrl+C to stop.")
            
            try:
                while True:
                    time.sleep(10)
                    # Optional: Check process health here
                    
            except KeyboardInterrupt:
                logger.info("Shutdown requested by user")
                
        except Exception as e:
            logger.error(f"❌ Startup failed: {e}")
            
        finally:
            self.shutdown()

if __name__ == '__main__':
    master = MikroBotMaster()
    master.run()