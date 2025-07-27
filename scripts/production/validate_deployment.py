#!/usr/bin/env python3
"""
MikroBot Deployment Validation Script
Above Robust™ Quality Assurance

Comprehensive pre-deployment validation and readiness assessment
"""

import os
import sys
import subprocess
import json
import yaml
from pathlib import Path
from typing import Dict, List, Tuple

class DeploymentValidator:
    def __init__(self):
        self.project_root = Path(__file__).parent.parent.parent
        self.errors = []
        self.warnings = []
        self.passed_checks = []

    def log_result(self, check_name: str, success: bool, message: str = "", critical: bool = False):
        """Log validation result"""
        if success:
            self.passed_checks.append(f"✅ {check_name}")
            if message:
                print(f"✅ {check_name}: {message}")
            else:
                print(f"✅ {check_name}")
        else:
            if critical:
                self.errors.append(f"❌ {check_name}: {message}")
                print(f"❌ CRITICAL - {check_name}: {message}")
            else:
                self.warnings.append(f"⚠️ {check_name}: {message}")
                print(f"⚠️ WARNING - {check_name}: {message}")

    def check_docker_availability(self) -> bool:
        """Validate Docker is installed and running"""
        try:
            result = subprocess.run(['docker', '--version'], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                version = result.stdout.strip()
                self.log_result("Docker Installation", True, version)
                
                # Check if Docker daemon is running
                result = subprocess.run(['docker', 'info'], capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    self.log_result("Docker Daemon", True, "Running")
                    return True
                else:
                    self.log_result("Docker Daemon", False, "Not running - Start Docker Desktop", critical=True)
                    return False
            else:
                self.log_result("Docker Installation", False, "Docker not found in PATH", critical=True)
                return False
        except Exception as e:
            self.log_result("Docker Availability", False, f"Exception: {str(e)}", critical=True)
            return False

    def check_docker_compose_files(self) -> bool:
        """Validate Docker Compose configuration files"""
        compose_file = self.project_root / "docker-compose.unified.yml"
        
        if not compose_file.exists():
            self.log_result("Docker Compose File", False, "docker-compose.unified.yml not found", critical=True)
            return False
        
        try:
            with open(compose_file, 'r') as f:
                compose_config = yaml.safe_load(f)
            
            # Check required services
            required_services = ['nginx', 'backend', 'frontend', 'redis', 'kafka', 'zookeeper', 'kafka-bridge']
            missing_services = []
            
            services = compose_config.get('services', {})
            for service in required_services:
                if service not in services:
                    missing_services.append(service)
            
            if missing_services:
                self.log_result("Docker Compose Services", False, f"Missing services: {', '.join(missing_services)}", critical=True)
                return False
            else:
                self.log_result("Docker Compose Services", True, f"All {len(required_services)} services defined")
                
            # Check networks configuration
            if 'networks' in compose_config and 'default' in compose_config['networks']:
                self.log_result("Docker Networks", True, "Unified network configured")
            else:
                self.log_result("Docker Networks", False, "Network configuration missing")
                
            return True
            
        except Exception as e:
            self.log_result("Docker Compose Validation", False, f"Parse error: {str(e)}", critical=True)
            return False

    def check_required_files(self) -> bool:
        """Check all required project files exist"""
        required_files = [
            # Core configuration
            "docker-compose.unified.yml",
            "requirements.txt",
            "manage.py",
            ".env.production",
            
            # Docker files
            "Dockerfile.backend",
            "Dockerfile.kafka-bridge",
            "frontend/Dockerfile",
            "frontend/nginx.conf",
            
            # Nginx configuration
            "nginx/nginx.conf",
            "nginx/default.conf",
            
            # Monitoring
            "monitoring/prometheus.yml",
            "monitoring/grafana/datasources/prometheus.yml",
            "monitoring/grafana/dashboards/dashboard.yml",
            
            # Scripts
            "deploy_production.bat",
            "stop_production.bat",
            "check_system_health.bat",
            "scripts/production/start_production_stack.py",
            "scripts/production/stop_production_stack.py",
        ]
        
        missing_files = []
        for file_path in required_files:
            full_path = self.project_root / file_path
            if not full_path.exists():
                missing_files.append(file_path)
        
        if missing_files:
            self.log_result("Required Files", False, f"Missing files: {', '.join(missing_files[:5])}", critical=True)
            return False
        else:
            self.log_result("Required Files", True, f"All {len(required_files)} files present")
            return True

    def check_environment_configuration(self) -> bool:
        """Validate environment configuration"""
        env_prod = self.project_root / ".env.production"
        
        if not env_prod.exists():
            self.log_result("Production Environment", False, ".env.production not found", critical=True)
            return False
        
        try:
            with open(env_prod, 'r') as f:
                env_content = f.read()
            
            required_vars = [
                'SECRET_KEY', 'DEBUG', 'ALLOWED_HOSTS',
                'KAFKA_BOOTSTRAP_SERVERS', 'REDIS_URL',
                'CORS_ALLOWED_ORIGINS'
            ]
            
            missing_vars = []
            for var in required_vars:
                if f"{var}=" not in env_content:
                    missing_vars.append(var)
            
            if missing_vars:
                self.log_result("Environment Variables", False, f"Missing: {', '.join(missing_vars)}")
                return False
            else:
                self.log_result("Environment Variables", True, f"All {len(required_vars)} variables defined")
                
            # Check for security issues
            if "SECRET_KEY=mikrobot_default_secret_key" in env_content:
                self.log_result("Security Configuration", False, "Using default SECRET_KEY - change for production")
            else:
                self.log_result("Security Configuration", True, "Custom SECRET_KEY configured")
                
            return True
            
        except Exception as e:
            self.log_result("Environment Validation", False, f"Read error: {str(e)}", critical=True)
            return False

    def check_port_availability(self) -> bool:
        """Check if required ports are available"""
        import socket
        
        required_ports = [80, 3000, 3001, 5000, 6379, 8000, 9090, 9092, 2181]
        busy_ports = []
        
        for port in required_ports:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(1)
                result = sock.connect_ex(('localhost', port))
                if result == 0:  # Port is in use
                    busy_ports.append(port)
        
        if busy_ports:
            self.log_result("Port Availability", False, f"Ports in use: {', '.join(map(str, busy_ports))}")
            return False
        else:
            self.log_result("Port Availability", True, f"All {len(required_ports)} ports available")
            return True

    def check_system_resources(self) -> bool:
        """Check system resource availability"""
        try:
            import psutil
            
            # Check memory
            memory = psutil.virtual_memory()
            memory_gb = memory.total / (1024**3)
            
            if memory_gb < 8:
                self.log_result("System Memory", False, f"{memory_gb:.1f}GB available, minimum 8GB recommended")
                return False
            else:
                self.log_result("System Memory", True, f"{memory_gb:.1f}GB available")
            
            # Check disk space
            disk = psutil.disk_usage('.')
            free_gb = disk.free / (1024**3)
            
            if free_gb < 10:
                self.log_result("Disk Space", False, f"{free_gb:.1f}GB free, minimum 10GB required")
                return False
            else:
                self.log_result("Disk Space", True, f"{free_gb:.1f}GB free")
                
            return True
            
        except ImportError:
            self.log_result("System Resources", False, "psutil not available, skipping resource check")
            return True

    def check_frontend_configuration(self) -> bool:
        """Validate frontend build configuration"""
        package_json = self.project_root / "frontend" / "package.json"
        
        if not package_json.exists():
            self.log_result("Frontend Package", False, "package.json not found", critical=True)
            return False
        
        try:
            with open(package_json, 'r') as f:
                package_config = json.load(f)
            
            # Check build script
            scripts = package_config.get('scripts', {})
            if 'build' not in scripts:
                self.log_result("Frontend Build Script", False, "No build script in package.json", critical=True)
                return False
            else:
                self.log_result("Frontend Build Script", True, "Build script configured")
            
            # Check required dependencies
            deps = package_config.get('dependencies', {})
            required_deps = ['react', 'react-dom', 'vite']
            missing_deps = [dep for dep in required_deps if dep not in deps]
            
            if missing_deps:
                self.log_result("Frontend Dependencies", False, f"Missing: {', '.join(missing_deps)}")
                return False
            else:
                self.log_result("Frontend Dependencies", True, "Core dependencies present")
                
            return True
            
        except Exception as e:
            self.log_result("Frontend Configuration", False, f"Parse error: {str(e)}", critical=True)
            return False

    def run_comprehensive_validation(self) -> bool:
        """Run all validation checks"""
        print("🔍 MikroBot Deployment Validation - Above Robust™")
        print("=" * 60)
        
        validation_checks = [
            ("Docker Environment", self.check_docker_availability),
            ("Required Files", self.check_required_files),
            ("Docker Compose Config", self.check_docker_compose_files),
            ("Environment Config", self.check_environment_configuration),
            ("Frontend Config", self.check_frontend_configuration),
            ("Port Availability", self.check_port_availability),
            ("System Resources", self.check_system_resources),
        ]
        
        all_passed = True
        
        for check_name, check_func in validation_checks:
            print(f"\n📋 Running: {check_name}")
            try:
                result = check_func()
                if not result:
                    all_passed = False
            except Exception as e:
                self.log_result(check_name, False, f"Exception: {str(e)}", critical=True)
                all_passed = False
        
        return all_passed

    def display_summary(self):
        """Display validation summary"""
        print("\n" + "=" * 60)
        print("📊 VALIDATION SUMMARY")
        print("=" * 60)
        
        print(f"\n✅ Passed Checks: {len(self.passed_checks)}")
        for check in self.passed_checks:
            print(f"  {check}")
        
        if self.warnings:
            print(f"\n⚠️ Warnings: {len(self.warnings)}")
            for warning in self.warnings:
                print(f"  {warning}")
        
        if self.errors:
            print(f"\n❌ Critical Errors: {len(self.errors)}")
            for error in self.errors:
                print(f"  {error}")
        
        print("\n" + "=" * 60)
        
        if not self.errors:
            print("🚀 VALIDATION PASSED - Ready for deployment!")
            print("Run: deploy_production.bat")
            return True
        else:
            print("🚨 VALIDATION FAILED - Fix critical errors before deployment")
            print("Fix the above errors and run validation again")
            return False

def main():
    """Main validation function"""
    validator = DeploymentValidator()
    
    try:
        success = validator.run_comprehensive_validation()
        result = validator.display_summary()
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n🛑 Validation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Validation failed with exception: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()