#!/usr/bin/env python3
"""
MikroBot Production Stack Shutdown Script
Above Robust™ Graceful Shutdown System

DevOps Excellence - Safe Service Termination
"""

import subprocess
import time
import requests
import sys

class MikroBotShutdownManager:
    def __init__(self):
        self.services = [
            'nginx',
            'backend', 
            'frontend',
            'kafka-bridge',
            'grafana',
            'prometheus',
            'kafka',
            'zookeeper',
            'redis'
        ]

    def run_command(self, command: str, description: str) -> bool:
        """Execute command with error handling"""
        print(f"🔧 {description}...")
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=60)
            if result.returncode == 0:
                print(f"✅ {description} - SUCCESS")
                return True
            else:
                print(f"⚠️ {description} - WARNING")
                print(f"Details: {result.stderr}")
                return False
        except subprocess.TimeoutExpired:
            print(f"⏰ {description} - TIMEOUT")
            return False
        except Exception as e:
            print(f"💥 {description} - EXCEPTION: {str(e)}")
            return False

    def graceful_shutdown(self) -> bool:
        """Perform graceful shutdown of all services"""
        print("🛑 MikroBot Production Stack Shutdown - Graceful Termination")
        print("=" * 60)
        
        # Step 1: Stop accepting new requests
        print("\n📋 Step 1: Stopping new request acceptance...")
        self.run_command(
            'docker-compose -f docker-compose.unified.yml exec nginx nginx -s quit',
            'Graceful Nginx shutdown'
        )
        
        # Step 2: Wait for active requests to complete
        print("\n📋 Step 2: Waiting for active requests to complete...")
        time.sleep(10)
        
        # Step 3: Stop application services
        print("\n📋 Step 3: Stopping application services...")
        app_services = ['frontend', 'backend', 'kafka-bridge']
        for service in app_services:
            self.run_command(
                f'docker-compose -f docker-compose.unified.yml stop {service}',
                f'Stop {service} service'
            )
        
        # Step 4: Stop monitoring services
        print("\n📋 Step 4: Stopping monitoring services...")
        monitoring_services = ['grafana', 'prometheus']
        for service in monitoring_services:
            self.run_command(
                f'docker-compose -f docker-compose.unified.yml stop {service}',
                f'Stop {service} service'
            )
        
        # Step 5: Stop infrastructure services
        print("\n📋 Step 5: Stopping infrastructure services...")
        infra_services = ['nginx', 'kafka', 'zookeeper', 'redis']
        for service in infra_services:
            self.run_command(
                f'docker-compose -f docker-compose.unified.yml stop {service}',
                f'Stop {service} service'
            )
        
        # Step 6: Clean shutdown
        print("\n📋 Step 6: Final cleanup...")
        self.run_command(
            'docker-compose -f docker-compose.unified.yml down',
            'Remove containers'
        )
        
        return True

    def emergency_shutdown(self) -> bool:
        """Emergency shutdown - force stop all services"""
        print("🚨 EMERGENCY SHUTDOWN - Force stopping all services")
        print("=" * 60)
        
        commands = [
            ('docker-compose -f docker-compose.unified.yml down --remove-orphans', 'Force stop all containers'),
            ('docker system prune -f', 'Clean Docker system'),
            ('docker volume prune -f', 'Clean unused volumes')
        ]
        
        for command, description in commands:
            self.run_command(command, description)
        
        return True

    def cleanup_resources(self) -> bool:
        """Clean up Docker resources"""
        print("\n🧹 Cleaning up Docker resources...")
        
        commands = [
            ('docker container prune -f', 'Remove stopped containers'),
            ('docker image prune -f', 'Remove dangling images'),
            ('docker network prune -f', 'Remove unused networks')
        ]
        
        for command, description in commands:
            self.run_command(command, description)
        
        return True

    def backup_data(self) -> bool:
        """Backup critical data before shutdown"""
        print("\n💾 Backing up critical data...")
        
        import datetime
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        
        commands = [
            (f'copy db.sqlite3 backups\\db_backup_{timestamp}.sqlite3', 'Backup trading database'),
            (f'copy .env .env_backup_{timestamp}', 'Backup environment configuration'),
            ('docker-compose -f docker-compose.unified.yml logs > logs\\shutdown_logs.txt', 'Export container logs')
        ]
        
        for command, description in commands:
            self.run_command(command, description)
        
        return True

def main():
    """Main shutdown function"""
    manager = MikroBotShutdownManager()
    
    if len(sys.argv) > 1 and sys.argv[1] == '--emergency':
        print("⚡ Emergency shutdown mode activated")
        manager.emergency_shutdown()
    else:
        print("🔄 Graceful shutdown mode activated")
        
        # Backup first
        manager.backup_data()
        
        # Graceful shutdown
        try:
            manager.graceful_shutdown()
        except Exception as e:
            print(f"💥 Graceful shutdown failed: {str(e)}")
            print("🚨 Switching to emergency shutdown...")
            manager.emergency_shutdown()
    
    # Final cleanup
    manager.cleanup_resources()
    
    print("\n✅ MikroBot Production Stack Shutdown Complete")
    print("📊 System ready for restart or maintenance")

if __name__ == "__main__":
    main()