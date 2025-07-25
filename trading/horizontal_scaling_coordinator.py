"""
Horizontal Scaling Coordinator for MikroBot Trading Factory
Multi-instance support with load balancing and distributed state management
"""
import os
import json
import time
import hashlib
import threading
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, asdict
from enum import Enum
import requests
from django.core.cache import cache
from django.conf import settings

logger = logging.getLogger(__name__)

class InstanceStatus(Enum):
    """Instance status enumeration"""
    STARTING = "starting"
    HEALTHY = "healthy"
    DEGRADED = "degraded" 
    UNHEALTHY = "unhealthy"
    SHUTTING_DOWN = "shutting_down"

@dataclass
class InstanceInfo:
    """Information about a scaling instance"""
    instance_id: str
    host: str
    port: int
    status: InstanceStatus
    last_heartbeat: datetime
    load_score: float  # 0.0 to 1.0
    connection_count: int
    active_trades: int
    cpu_usage: float
    memory_usage: float
    version: str
    capabilities: List[str]
    
    @property
    def is_healthy(self) -> bool:
        """Check if instance is healthy"""
        return (self.status == InstanceStatus.HEALTHY and
                self.last_heartbeat > datetime.now() - timedelta(minutes=2) and
                self.cpu_usage < 0.9 and
                self.memory_usage < 0.9)
    
    @property
    def endpoint_url(self) -> str:
        """Get instance endpoint URL"""
        return f"http://{self.host}:{self.port}"

@dataclass
class LoadBalancerConfig:
    """Load balancer configuration"""
    algorithm: str = "round_robin"  # round_robin, least_conn, weighted_round_robin
    session_affinity: bool = True
    health_check_interval: int = 30
    max_retries: int = 3
    timeout_seconds: int = 5
    
class HorizontalScalingCoordinator:
    """
    Horizontal Scaling Coordinator for Multi-Instance MikroBot
    Manages load balancing, service discovery, and distributed state
    """
    
    def __init__(self):
        self.instance_id = os.environ.get('INSTANCE_ID', f'mikrobot-{int(time.time())}')
        self.host = os.environ.get('INSTANCE_HOST', '127.0.0.1')
        self.port = int(os.environ.get('INSTANCE_PORT', '8000'))
        
        # Get scaling configuration
        self.scaling_config = getattr(settings, 'HORIZONTAL_SCALING_CONFIG', {})
        self.clustering_enabled = self.scaling_config.get('clustering_enabled', False)
        
        # Instance registry
        self.instances: Dict[str, InstanceInfo] = {}
        self.local_instance: Optional[InstanceInfo] = None
        self.registry_lock = threading.RLock()
        
        # Load balancer configuration
        self.lb_config = LoadBalancerConfig(
            algorithm=self.scaling_config.get('load_balancer_algorithm', 'round_robin'),
            session_affinity=self.scaling_config.get('session_affinity_enabled', True),
            health_check_interval=self.scaling_config.get('health_check_interval', 30),
        )
        
        # Session affinity mapping
        self.session_affinity_map: Dict[str, str] = {}  # session_id -> instance_id
        self.affinity_lock = threading.RLock()
        
        # Current request index for round-robin
        self.round_robin_index = 0
        self.round_robin_lock = threading.Lock()
        
        # Background threads
        self.heartbeat_thread: Optional[threading.Thread] = None
        self.health_check_thread: Optional[threading.Thread] = None
        self.cleanup_thread: Optional[threading.Thread] = None
        
        # Performance metrics
        self.metrics = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'load_balancing_decisions': 0,
            'instance_failovers': 0,
            'session_affinity_hits': 0,
        }
        
        if self.clustering_enabled:
            self._initialize_clustering()
    
    def _initialize_clustering(self):
        """Initialize clustering components"""
        logger.info(f"Initializing horizontal scaling for instance {self.instance_id}")
        
        # Register local instance
        self.local_instance = InstanceInfo(
            instance_id=self.instance_id,
            host=self.host,
            port=self.port,
            status=InstanceStatus.STARTING,
            last_heartbeat=datetime.now(),
            load_score=0.0,
            connection_count=0,
            active_trades=0,
            cpu_usage=0.0,
            memory_usage=0.0,
            version="1.0.0",
            capabilities=["trading", "signal_processing", "risk_management"]
        )
        
        # Start background threads
        self.heartbeat_thread = threading.Thread(
            target=self._heartbeat_loop,
            daemon=True
        )
        self.heartbeat_thread.start()
        
        self.health_check_thread = threading.Thread(
            target=self._health_check_loop,
            daemon=True
        )
        self.health_check_thread.start()
        
        self.cleanup_thread = threading.Thread(
            target=self._cleanup_loop,
            daemon=True
        )
        self.cleanup_thread.start()
        
        # Mark as healthy after initialization
        if self.local_instance:
            self.local_instance.status = InstanceStatus.HEALTHY
            self._register_instance(self.local_instance)
    
    def _register_instance(self, instance: InstanceInfo):
        """Register instance in distributed registry"""
        try:
            # Store in distributed cache for discovery
            cache_key = f"mikrobot_instance_{instance.instance_id}"
            instance_data = asdict(instance)
            # Convert datetime to ISO string for JSON serialization
            instance_data['last_heartbeat'] = instance.last_heartbeat.isoformat()
            instance_data['status'] = instance.status.value
            
            cache.set(cache_key, instance_data, timeout=300)  # 5 minutes TTL
            
            # Update local registry
            with self.registry_lock:
                self.instances[instance.instance_id] = instance
            
            logger.info(f"Registered instance {instance.instance_id} at {instance.endpoint_url}")
            
        except Exception as e:
            logger.error(f"Failed to register instance {instance.instance_id}: {e}")
    
    def _discover_instances(self) -> List[InstanceInfo]:
        """Discover other instances from distributed registry"""
        discovered_instances = []
        
        try:
            # Get all instance keys from cache
            # This is a simplified approach - in production, use proper service discovery
            instance_pattern = "mikrobot_instance_*"
            
            # For demonstration, we'll check a few possible instance IDs
            for i in range(1, 11):  # Check up to 10 instances
                cache_key = f"mikrobot_instance_mikrobot-{i}"
                instance_data = cache.get(cache_key)
                
                if instance_data:
                    try:
                        # Convert back from dict
                        instance_data['last_heartbeat'] = datetime.fromisoformat(instance_data['last_heartbeat'])
                        instance_data['status'] = InstanceStatus(instance_data['status'])
                        
                        instance = InstanceInfo(**instance_data)
                        if instance.instance_id != self.instance_id:  # Don't include self
                            discovered_instances.append(instance)
                            
                    except Exception as e:
                        logger.warning(f"Failed to parse instance data: {e}")
            
            logger.debug(f"Discovered {len(discovered_instances)} instances")
            return discovered_instances
            
        except Exception as e:
            logger.error(f"Instance discovery failed: {e}")
            return []
    
    def get_target_instance(self, session_id: Optional[str] = None, 
                          request_path: str = "", 
                          capabilities: Optional[List[str]] = None) -> Optional[InstanceInfo]:
        """
        Select target instance using load balancing algorithm
        """
        with self.registry_lock:
            healthy_instances = [
                instance for instance in self.instances.values()
                if instance.is_healthy
            ]
            
            if not healthy_instances:
                logger.warning("No healthy instances available")
                return None
            
            # Filter by capabilities if specified
            if capabilities:
                capable_instances = [
                    instance for instance in healthy_instances
                    if all(cap in instance.capabilities for cap in capabilities)
                ]
                if capable_instances:
                    healthy_instances = capable_instances
            
            # Session affinity check (sticky sessions)
            if session_id and self.lb_config.session_affinity:
                with self.affinity_lock:
                    if session_id in self.session_affinity_map:
                        target_instance_id = self.session_affinity_map[session_id]
                        for instance in healthy_instances:
                            if instance.instance_id == target_instance_id:
                                self.metrics['session_affinity_hits'] += 1
                                logger.debug(f"Session affinity: {session_id} -> {target_instance_id}")
                                return instance
                        
                        # Remove invalid affinity mapping
                        del self.session_affinity_map[session_id]
            
            # Load balancing algorithm
            selected_instance = None
            
            if self.lb_config.algorithm == "round_robin":
                selected_instance = self._round_robin_selection(healthy_instances)
                
            elif self.lb_config.algorithm == "least_conn":
                selected_instance = self._least_connections_selection(healthy_instances)
                
            elif self.lb_config.algorithm == "weighted_round_robin":
                selected_instance = self._weighted_round_robin_selection(healthy_instances)
                
            else:
                # Default to round robin
                selected_instance = self._round_robin_selection(healthy_instances)
            
            # Establish session affinity if enabled
            if selected_instance and session_id and self.lb_config.session_affinity:
                with self.affinity_lock:
                    self.session_affinity_map[session_id] = selected_instance.instance_id
            
            self.metrics['load_balancing_decisions'] += 1
            
            if selected_instance:
                logger.debug(f"Selected instance {selected_instance.instance_id} for request")
            
            return selected_instance
    
    def _round_robin_selection(self, instances: List[InstanceInfo]) -> InstanceInfo:
        """Round robin load balancing"""
        with self.round_robin_lock:
            selected = instances[self.round_robin_index % len(instances)]
            self.round_robin_index = (self.round_robin_index + 1) % len(instances)
            return selected
    
    def _least_connections_selection(self, instances: List[InstanceInfo]) -> InstanceInfo:
        """Least connections load balancing"""
        return min(instances, key=lambda x: x.connection_count)
    
    def _weighted_round_robin_selection(self, instances: List[InstanceInfo]) -> InstanceInfo:
        """Weighted round robin based on load score"""
        # Invert load score for weighting (lower load = higher weight)
        weights = [1.0 - instance.load_score for instance in instances]
        total_weight = sum(weights)
        
        if total_weight == 0:
            return instances[0]
        
        # Select based on weights
        import random
        r = random.uniform(0, total_weight)
        cumulative = 0
        
        for i, weight in enumerate(weights):
            cumulative += weight
            if r <= cumulative:
                return instances[i]
        
        return instances[-1]  # Fallback
    
    def proxy_request(self, target_instance: InstanceInfo, 
                     request_path: str, method: str = "POST",
                     data: Optional[Dict[str, Any]] = None,
                     timeout: int = 30) -> Dict[str, Any]:
        """
        Proxy request to target instance with retry logic
        """
        url = f"{target_instance.endpoint_url}{request_path}"
        
        for attempt in range(self.lb_config.max_retries):
            try:
                if method.upper() == "POST":
                    response = requests.post(
                        url,
                        json=data,
                        timeout=timeout,
                        headers={'Content-Type': 'application/json'}
                    )
                else:
                    response = requests.get(url, timeout=timeout)
                
                if response.status_code == 200:
                    self.metrics['successful_requests'] += 1
                    return response.json()
                else:
                    logger.warning(f"Request to {url} failed with status {response.status_code}")
                    
            except requests.RequestException as e:
                logger.warning(f"Request attempt {attempt + 1} to {url} failed: {e}")
                
                if attempt == self.lb_config.max_retries - 1:
                    # Mark instance as potentially unhealthy
                    self._handle_instance_failure(target_instance)
                    self.metrics['failed_requests'] += 1
                    raise
                
                time.sleep(0.1 * (2 ** attempt))  # Exponential backoff
        
        self.metrics['failed_requests'] += 1
        raise Exception(f"All retry attempts failed for {url}")
    
    def _handle_instance_failure(self, failed_instance: InstanceInfo):
        """Handle instance failure and failover"""
        logger.warning(f"Instance {failed_instance.instance_id} appears to be failing")
        
        with self.registry_lock:
            if failed_instance.instance_id in self.instances:
                self.instances[failed_instance.instance_id].status = InstanceStatus.UNHEALTHY
                
                # Remove session affinity mappings for failed instance
                with self.affinity_lock:
                    sessions_to_remove = [
                        session_id for session_id, instance_id in self.session_affinity_map.items()
                        if instance_id == failed_instance.instance_id
                    ]
                    
                    for session_id in sessions_to_remove:
                        del self.session_affinity_map[session_id]
                
                self.metrics['instance_failovers'] += 1
                logger.info(f"Marked instance {failed_instance.instance_id} as unhealthy")
    
    def _heartbeat_loop(self):
        """Send periodic heartbeats to maintain instance registration"""
        while True:
            try:
                if self.local_instance:
                    # Update instance metrics
                    self._update_local_instance_metrics()
                    
                    # Send heartbeat
                    self.local_instance.last_heartbeat = datetime.now()
                    self._register_instance(self.local_instance)
                
                time.sleep(30)  # Heartbeat every 30 seconds
                
            except Exception as e:
                logger.error(f"Heartbeat error: {e}")
                time.sleep(5)
    
    def _health_check_loop(self):
        """Periodic health checks of other instances"""
        while True:
            try:
                # Discover instances
                discovered = self._discover_instances()
                
                with self.registry_lock:
                    # Update instance registry
                    for instance in discovered:
                        self.instances[instance.instance_id] = instance
                    
                    # Health check each instance
                    for instance_id, instance in list(self.instances.items()):
                        if instance_id == self.instance_id:
                            continue  # Skip self
                        
                        if not self._health_check_instance(instance):
                            logger.warning(f"Health check failed for {instance_id}")
                            instance.status = InstanceStatus.UNHEALTHY
                
                time.sleep(self.lb_config.health_check_interval)
                
            except Exception as e:
                logger.error(f"Health check loop error: {e}")
                time.sleep(10)
    
    def _health_check_instance(self, instance: InstanceInfo) -> bool:
        """Perform health check on specific instance"""
        try:
            health_url = f"{instance.endpoint_url}{self.scaling_config.get('health_check_path', '/health/')}"
            response = requests.get(health_url, timeout=5)
            return response.status_code == 200
            
        except requests.RequestException:
            return False
    
    def _cleanup_loop(self):
        """Cleanup expired instances and sessions"""
        while True:
            try:
                current_time = datetime.now()
                
                with self.registry_lock:
                    # Remove expired instances
                    expired_instances = [
                        instance_id for instance_id, instance in self.instances.items()
                        if current_time - instance.last_heartbeat > timedelta(minutes=5)
                    ]
                    
                    for instance_id in expired_instances:
                        del self.instances[instance_id]
                        logger.info(f"Removed expired instance {instance_id}")
                
                # Clean up session affinity mappings
                with self.affinity_lock:
                    timeout = timedelta(hours=1)  # Session affinity timeout
                    expired_sessions = [
                        session_id for session_id, instance_id in self.session_affinity_map.items()
                        if instance_id not in self.instances
                    ]
                    
                    for session_id in expired_sessions:
                        del self.session_affinity_map[session_id]
                
                time.sleep(300)  # Cleanup every 5 minutes
                
            except Exception as e:
                logger.error(f"Cleanup loop error: {e}")
                time.sleep(60)
    
    def _update_local_instance_metrics(self):
        """Update local instance performance metrics"""
        if not self.local_instance:
            return
        
        try:
            # Get system metrics
            import psutil
            
            self.local_instance.cpu_usage = psutil.cpu_percent(interval=0.1) / 100.0
            memory = psutil.virtual_memory()
            self.local_instance.memory_usage = memory.percent / 100.0
            
            # Calculate load score (0.0 to 1.0)
            load_factors = [
                self.local_instance.cpu_usage,
                self.local_instance.memory_usage,
                min(self.local_instance.connection_count / 100.0, 1.0),  # Normalize connections
                min(self.local_instance.active_trades / 50.0, 1.0),      # Normalize trades
            ]
            
            self.local_instance.load_score = sum(load_factors) / len(load_factors)
            
        except ImportError:
            # Fallback if psutil not available
            self.local_instance.load_score = 0.5
        except Exception as e:
            logger.warning(f"Failed to update instance metrics: {e}")
    
    def get_cluster_status(self) -> Dict[str, Any]:
        """Get comprehensive cluster status"""
        with self.registry_lock:
            healthy_count = sum(1 for instance in self.instances.values() if instance.is_healthy)
            total_connections = sum(instance.connection_count for instance in self.instances.values())
            total_trades = sum(instance.active_trades for instance in self.instances.values())
            
            return {
                'cluster_enabled': self.clustering_enabled,
                'local_instance_id': self.instance_id,
                'total_instances': len(self.instances),
                'healthy_instances': healthy_count,
                'unhealthy_instances': len(self.instances) - healthy_count,
                'total_connections': total_connections,
                'total_active_trades': total_trades,
                'load_balancer_algorithm': self.lb_config.algorithm,
                'session_affinity_enabled': self.lb_config.session_affinity,
                'active_sessions': len(self.session_affinity_map),
                'performance_metrics': self.metrics,
                'instances': [
                    {
                        'instance_id': instance.instance_id,
                        'endpoint': instance.endpoint_url,
                        'status': instance.status.value,
                        'load_score': round(instance.load_score, 3),
                        'connection_count': instance.connection_count,
                        'active_trades': instance.active_trades,
                        'cpu_usage': round(instance.cpu_usage, 3),
                        'memory_usage': round(instance.memory_usage, 3),
                        'last_heartbeat': instance.last_heartbeat.isoformat(),
                        'is_healthy': instance.is_healthy
                    }
                    for instance in self.instances.values()
                ]
            }
    
    def shutdown(self):
        """Gracefully shutdown scaling coordinator"""
        logger.info("Shutting down horizontal scaling coordinator")
        
        if self.local_instance:
            self.local_instance.status = InstanceStatus.SHUTTING_DOWN
            self._register_instance(self.local_instance)
        
        # Wait for threads to finish
        time.sleep(2)

# Global scaling coordinator instance
_scaling_coordinator: Optional[HorizontalScalingCoordinator] = None

def get_scaling_coordinator() -> HorizontalScalingCoordinator:
    """Get global horizontal scaling coordinator instance"""
    global _scaling_coordinator
    if _scaling_coordinator is None:
        _scaling_coordinator = HorizontalScalingCoordinator()
    return _scaling_coordinator

def distribute_request(request_path: str, data: Optional[Dict[str, Any]] = None,
                      session_id: Optional[str] = None,
                      capabilities: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Distribute request across cluster instances
    """
    coordinator = get_scaling_coordinator()
    
    if not coordinator.clustering_enabled:
        # Clustering disabled, handle locally
        raise NotImplementedError("Local request handling not implemented")
    
    # Select target instance
    target_instance = coordinator.get_target_instance(
        session_id=session_id,
        request_path=request_path,
        capabilities=capabilities
    )
    
    if not target_instance:
        raise Exception("No healthy instances available for request")
    
    # Proxy request to target instance
    return coordinator.proxy_request(target_instance, request_path, "POST", data)