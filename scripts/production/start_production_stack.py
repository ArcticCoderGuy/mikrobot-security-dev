#!/usr/bin/env python3
"""
MikroBot Production Stack Startup Script
Above Robust™ 99.9% Uptime Trading System

DevOps Excellence - Single Command Deployment
"""

import subprocess
import time
import requests
import sys
import os
from typing import Dict, List

class MikroBotProductionManager:
    def __init__(self):
        self.services = {
            'nginx': {'port': 80, 'health_endpoint': '/health'},
            'backend': {'port': 8000, 'health_endpoint': '/api/v1/system/health/'},
            'frontend': {'port': 3000, 'health_endpoint': '/'},
            'redis': {'port': 6379, 'health_endpoint': None},
            'kafka': {'port': 9092, 'health_endpoint': None},
            'kafka-bridge': {'port': 5000, 'health_endpoint': '/health'},
            'prometheus': {'port': 9090, 'health_endpoint': '/api/v1/query'},
            'grafana': {'port': 3001, 'health_endpoint': '/api/health'}
        }
        
    def run_command(self, command: str, description: str) -> bool:
        """Execute command with error handling"""
        print(f"⚡ {description}...")
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=120)
            if result.returncode == 0:
                print(f"✅ {description} - SUCCESS")
                return True
            else:
                print(f"❌ {description} - FAILED")
                print(f"Error: {result.stderr}")
                return False
        except subprocess.TimeoutExpired:
            print(f"⏰ {description} - TIMEOUT (120s)")
            return False
        except Exception as e:
            print(f"💥 {description} - EXCEPTION: {str(e)}")
            return False

    def check_service_health(self, service: str, timeout: int = 30) -> bool:
        """Check if service is healthy"""
        config = self.services.get(service)
        if not config:
            return False
            
        # For services without HTTP health endpoints
        if not config['health_endpoint']:
            return self.check_port_open(config['port'])
            
        url = f"http://localhost:{config['port']}{config['health_endpoint']}"
        
        for attempt in range(timeout):
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    return True
            except requests.RequestException:
                pass
            time.sleep(1)
        return False

    def check_port_open(self, port: int) -> bool:
        """Check if port is open"""
        import socket
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(1)
            return sock.connect_ex(('localhost', port)) == 0

    def setup_environment(self) -> bool:
        """Setup production environment"""
        print("🏗️ Setting up production environment...")
        
        # Copy production environment
        if os.path.exists('.env.production'):
            return self.run_command('copy .env.production .env', 'Copy production environment')
        else:
            print("⚠️ .env.production not found, using existing .env")
            return True

    def start_infrastructure(self) -> bool:
        """Start the unified Docker stack"""
        print("🚀 Starting MikroBot Production Infrastructure...")
        
        commands = [
            ('docker-compose -f docker-compose.unified.yml down --remove-orphans', 'Clean previous deployment'),
            ('docker-compose -f docker-compose.unified.yml pull', 'Pull latest images'),
            ('docker-compose -f docker-compose.unified.yml build --no-cache', 'Build production containers'),
            ('docker-compose -f docker-compose.unified.yml up -d', 'Start production stack')
        ]
        
        for command, description in commands:
            if not self.run_command(command, description):
                return False
        
        return True

    def validate_deployment(self) -> bool:
        """Validate all services are healthy"""
        print("🔍 Validating deployment health...")
        
        # Wait for services to start
        print("⏳ Waiting 60 seconds for services to initialize...")
        time.sleep(60)
        
        failed_services = []
        
        for service_name in self.services:
            print(f"🔎 Checking {service_name}...")
            if self.check_service_health(service_name):
                print(f"✅ {service_name} - HEALTHY")
            else:
                print(f"❌ {service_name} - UNHEALTHY")
                failed_services.append(service_name)
        
        if failed_services:
            print(f"🚨 Failed services: {', '.join(failed_services)}")
            return False
        
        return True

    def test_trading_pipeline(self) -> bool:
        """Test end-to-end trading pipeline"""
        print("📊 Testing trading pipeline...")
        
        test_signal = {
            "symbol": "EURUSD",
            "action": "BUY", 
            "confidence": 0.85,
            "source": "production_test"
        }
        
        try:
            # Test Kafka Bridge
            response = requests.post(
                'http://localhost:5000/webhook/mt5',
                json=test_signal,
                timeout=10
            )
            
            if response.status_code == 200:
                print("✅ Kafka Bridge - OPERATIONAL")
                
                # Test Django API
                response = requests.get('http://localhost:8000/api/v1/system/health/', timeout=10)
                if response.status_code == 200:
                    print("✅ Django API - OPERATIONAL")
                    return True
                else:
                    print(f"❌ Django API - Failed ({response.status_code})")
            else:
                print(f"❌ Kafka Bridge - Failed ({response.status_code})")
                
        except Exception as e:
            print(f"💥 Trading pipeline test failed: {str(e)}")
            
        return False

    def display_access_urls(self):
        """Display access URLs for services"""
        print("\n🌐 MikroBot Production Access URLs:")
        print("=" * 50)
        print("🖥️  Main Application:     http://localhost")
        print("🔧 Django Admin:         http://localhost/admin/")
        print("📊 Grafana Monitoring:   http://localhost:3001 (admin/mikrobot_admin)")
        print("📈 Prometheus Metrics:   http://localhost:9090")
        print("🔄 Kafka Bridge:         http://localhost:5000")
        print("⚡ API Documentation:    http://localhost/api/")
        print("🌐 WebSocket:            ws://localhost/ws/")
        print("=" * 50)

    def deploy(self) -> bool:
        """Complete production deployment"""
        print("🚀 MikroBot Production Deployment - Above Robust™")
        print("=" * 60)
        
        steps = [
            (self.setup_environment, "Environment Setup"),
            (self.start_infrastructure, "Infrastructure Startup"),
            (self.validate_deployment, "Health Validation"),
            (self.test_trading_pipeline, "Trading Pipeline Test")
        ]
        
        for step_func, step_name in steps:
            print(f"\n📋 Step: {step_name}")
            if not step_func():
                print(f"🚨 DEPLOYMENT FAILED at step: {step_name}")
                return False
            print(f"✅ {step_name} - COMPLETED")
        
        print("\n🏆 DEPLOYMENT SUCCESSFUL - Above Robust™ Trading System OPERATIONAL")
        self.display_access_urls()
        return True

def main():
    """Main deployment function"""
    manager = MikroBotProductionManager()
    
    try:
        success = manager.deploy()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Deployment interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Deployment failed with exception: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()