# Dynamic API integration for FinPulse India
import asyncio
import aiohttp
import json
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass, asdict
from enum import Enum
import random
import time
from concurrent.futures import ThreadPoolExecutor
from backend.discovery.endpoint_tester import endpoint_tester, EndpointTestResult, EndpointStatus
from backend.discovery.quality_assessor import quality_assessor, QualityMetrics

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IntegrationStatus(Enum):
    ACTIVE = "active"
    STANDBY = "standby" 
    FAILED = "failed"
    TESTING = "testing"
    DISABLED = "disabled"

@dataclass
class APIEndpoint:
    """API endpoint configuration"""
    id: str
    url: str
    method: str
    headers: Dict[str, str]
    params: Dict[str, Any]
    data_transformer: Optional[str]  # Function name to transform data
    priority: int  # 1 = highest priority
    status: IntegrationStatus
    last_tested: Optional[datetime]
    success_rate: float
    average_response_time: float
    quality_score: float
    failover_endpoints: List[str]  # IDs of backup endpoints
    rate_limit: Optional[Dict[str, int]]  # {"requests_per_minute": 60}
    
class APIRouter:
    """Intelligent API routing with failover and load balancing"""
    
    def __init__(self):
        self.endpoints: Dict[str, APIEndpoint] = {}
        self.endpoint_groups: Dict[str, List[str]] = {}  # {"stock_prices": ["endpoint1", "endpoint2"]}
        self.request_history: Dict[str, List[datetime]] = {}  # For rate limiting
        self.circuit_breakers: Dict[str, Dict[str, Any]] = {}  # Circuit breaker state
        self.performance_cache: Dict[str, Any] = {}  # Cache recent performance data
        
        # Circuit breaker configuration
        self.circuit_breaker_config = {
            'failure_threshold': 5,  # Failures before opening circuit
            'timeout': 60,  # Seconds to wait before half-open
            'success_threshold': 3   # Successes needed to close circuit
        }
    
    def register_endpoint(self, endpoint: APIEndpoint, group: str = None):
        """Register a new API endpoint"""
        self.endpoints[endpoint.id] = endpoint
        
        # Initialize circuit breaker
        self.circuit_breakers[endpoint.id] = {
            'state': 'closed',  # closed, open, half-open
            'failure_count': 0,
            'last_failure_time': None,
            'success_count': 0
        }
        
        # Add to group if specified
        if group:
            if group not in self.endpoint_groups:
                self.endpoint_groups[group] = []
            self.endpoint_groups[group].append(endpoint.id)
        
        logger.info(f"Registered endpoint {endpoint.id} for group {group}")
    
    def _check_rate_limit(self, endpoint_id: str) -> bool:
        """Check if endpoint is within rate limits"""
        endpoint = self.endpoints[endpoint_id]
        if not endpoint.rate_limit:
            return True
        
        now = datetime.now()
        history_key = f"{endpoint_id}_requests"
        
        # Initialize history if not exists
        if history_key not in self.request_history:
            self.request_history[history_key] = []
        
        # Clean old requests
        cutoff_time = now - timedelta(minutes=1)
        self.request_history[history_key] = [
            req_time for req_time in self.request_history[history_key] 
            if req_time > cutoff_time
        ]
        
        # Check limit
        requests_per_minute = endpoint.rate_limit.get('requests_per_minute', float('inf'))
        if len(self.request_history[history_key]) >= requests_per_minute:
            return False
        
        return True
    
    def _update_circuit_breaker(self, endpoint_id: str, success: bool):
        """Update circuit breaker state based on request result"""
        breaker = self.circuit_breakers[endpoint_id]
        config = self.circuit_breaker_config
        
        if success:
            if breaker['state'] == 'half-open':
                breaker['success_count'] += 1
                if breaker['success_count'] >= config['success_threshold']:
                    breaker['state'] = 'closed'
                    breaker['failure_count'] = 0
                    breaker['success_count'] = 0
                    logger.info(f"Circuit breaker closed for endpoint {endpoint_id}")
            elif breaker['state'] == 'closed':
                breaker['failure_count'] = max(0, breaker['failure_count'] - 1)
        else:
            breaker['failure_count'] += 1
            breaker['last_failure_time'] = datetime.now()
            
            if breaker['state'] == 'closed' and breaker['failure_count'] >= config['failure_threshold']:
                breaker['state'] = 'open'
                logger.warning(f"Circuit breaker opened for endpoint {endpoint_id}")
            elif breaker['state'] == 'half-open':
                breaker['state'] = 'open'
                breaker['success_count'] = 0
    
    def _can_call_endpoint(self, endpoint_id: str) -> bool:
        """Check if endpoint can be called (rate limit + circuit breaker)"""
        # Check rate limit
        if not self._check_rate_limit(endpoint_id):
            return False
        
        # Check circuit breaker
        breaker = self.circuit_breakers[endpoint_id]
        now = datetime.now()
        
        if breaker['state'] == 'open':
            if breaker['last_failure_time']:
                time_since_failure = (now - breaker['last_failure_time']).total_seconds()
                if time_since_failure >= self.circuit_breaker_config['timeout']:
                    breaker['state'] = 'half-open'
                    breaker['success_count'] = 0
                    logger.info(f"Circuit breaker half-opened for endpoint {endpoint_id}")
                    return True
                else:
                    return False
            return False
        
        return True
    
    def get_best_endpoint(self, group: str, exclude: List[str] = None) -> Optional[APIEndpoint]:
        """Get the best available endpoint from a group"""
        if group not in self.endpoint_groups:
            return None
        
        exclude = exclude or []
        available_endpoints = [
            self.endpoints[ep_id] for ep_id in self.endpoint_groups[group]
            if ep_id not in exclude 
            and self.endpoints[ep_id].status == IntegrationStatus.ACTIVE
            and self._can_call_endpoint(ep_id)
        ]
        
        if not available_endpoints:
            return None
        
        # Score endpoints based on multiple factors
        def score_endpoint(endpoint: APIEndpoint) -> float:
            score = 0.0
            
            # Quality score (40%)
            score += endpoint.quality_score * 0.4
            
            # Success rate (30%)
            score += endpoint.success_rate * 0.3
            
            # Response time (20%) - inverse relationship
            if endpoint.average_response_time > 0:
                time_score = max(0, 1.0 - (endpoint.average_response_time / 5.0))  # 5s = 0 score
                score += time_score * 0.2
            
            # Priority (10%) - lower number = higher priority
            priority_score = max(0, 1.0 - (endpoint.priority / 10.0))  # Priority 10 = 0 score
            score += priority_score * 0.1
            
            return score
        
        # Sort by score and return best
        available_endpoints.sort(key=score_endpoint, reverse=True)
        return available_endpoints[0]
    
    async def call_endpoint_with_failover(self, group: str, transform_data: bool = True, 
                                        max_retries: int = 3) -> Dict[str, Any]:
        """Call endpoint with intelligent failover"""
        tried_endpoints = []
        last_error = None
        
        for attempt in range(max_retries):
            endpoint = self.get_best_endpoint(group, exclude=tried_endpoints)
            
            if not endpoint:
                break
            
            try:
                # Record request for rate limiting
                history_key = f"{endpoint.id}_requests"
                if history_key not in self.request_history:
                    self.request_history[history_key] = []
                self.request_history[history_key].append(datetime.now())
                
                # Make the API call
                result = await self._make_api_call(endpoint)
                
                # Update circuit breaker
                self._update_circuit_breaker(endpoint.id, True)
                
                # Transform data if requested
                if transform_data and endpoint.data_transformer:
                    result = self._transform_data(result, endpoint.data_transformer)
                
                return {
                    'success': True,
                    'data': result,
                    'endpoint_used': endpoint.id,
                    'attempt': attempt + 1,
                    'response_time': getattr(result, 'response_time', None)
                }
                
            except Exception as e:
                logger.error(f"Error calling endpoint {endpoint.id}: {e}")
                last_error = e
                tried_endpoints.append(endpoint.id)
                
                # Update circuit breaker
                self._update_circuit_breaker(endpoint.id, False)
                
                # Wait before retry
                if attempt < max_retries - 1:
                    await asyncio.sleep(0.5 * (attempt + 1))
        
        return {
            'success': False,
            'error': str(last_error) if last_error else 'No available endpoints',
            'tried_endpoints': tried_endpoints,
            'total_attempts': len(tried_endpoints)
        }
    
    async def _make_api_call(self, endpoint: APIEndpoint) -> Dict[str, Any]:
        """Make actual API call to endpoint"""
        start_time = time.time()
        
        async with aiohttp.ClientSession() as session:
            async with session.request(
                method=endpoint.method,
                url=endpoint.url,
                headers=endpoint.headers,
                params=endpoint.params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                
                response_time = time.time() - start_time
                
                if response.status != 200:
                    raise Exception(f"HTTP {response.status}: {await response.text()}")
                
                try:
                    data = await response.json()
                except:
                    data = await response.text()
                
                # Update endpoint performance metrics
                self._update_endpoint_performance(endpoint.id, response_time, True)
                
                return {
                    'data': data,
                    'response_time': response_time,
                    'status_code': response.status
                }
    
    def _update_endpoint_performance(self, endpoint_id: str, response_time: float, success: bool):
        """Update endpoint performance metrics"""
        endpoint = self.endpoints[endpoint_id]
        
        # Update response time (rolling average)
        if endpoint.average_response_time == 0:
            endpoint.average_response_time = response_time
        else:
            # Weighted average favoring recent performance
            endpoint.average_response_time = (endpoint.average_response_time * 0.8) + (response_time * 0.2)
        
        # Update success rate
        cache_key = f"{endpoint_id}_recent_results"
        if cache_key not in self.performance_cache:
            self.performance_cache[cache_key] = []
        
        self.performance_cache[cache_key].append(success)
        
        # Keep only last 50 results
        if len(self.performance_cache[cache_key]) > 50:
            self.performance_cache[cache_key] = self.performance_cache[cache_key][-50:]
        
        # Calculate success rate
        recent_results = self.performance_cache[cache_key]
        endpoint.success_rate = sum(recent_results) / len(recent_results)
        
        # Update last tested time
        endpoint.last_tested = datetime.now()
    
    def _transform_data(self, data: Any, transformer_name: str) -> Any:
        """Apply data transformation based on transformer name"""
        # This would implement various data transformations
        # For now, return data as-is
        transformers = {
            'stock_price_normalizer': self._normalize_stock_price,
            'news_formatter': self._format_news_data,
            'market_data_cleaner': self._clean_market_data
        }
        
        if transformer_name in transformers:
            return transformers[transformer_name](data)
        
        return data
    
    def _normalize_stock_price(self, data: Any) -> Dict[str, Any]:
        """Normalize stock price data to common format"""
        # Implementation would depend on specific API formats
        return data
    
    def _format_news_data(self, data: Any) -> Dict[str, Any]:
        """Format news data to common structure"""
        # Implementation would depend on specific API formats
        return data
    
    def _clean_market_data(self, data: Any) -> Dict[str, Any]:
        """Clean and standardize market data"""
        # Implementation would depend on specific API formats
        return data
    
    async def health_check_all_endpoints(self) -> Dict[str, Any]:
        """Perform health check on all registered endpoints"""
        results = {}
        
        async with endpoint_tester as tester:
            for endpoint_id, endpoint in self.endpoints.items():
                try:
                    # Test endpoint
                    test_config = {
                        'url': endpoint.url,
                        'method': endpoint.method,
                        'headers': endpoint.headers,
                        'params': endpoint.params
                    }
                    
                    test_results = await tester.test_multiple_endpoints([test_config])
                    
                    if test_results:
                        result = test_results[0]
                        
                        # Update endpoint status based on test
                        if result.status == EndpointStatus.ACTIVE:
                            endpoint.status = IntegrationStatus.ACTIVE
                        else:
                            endpoint.status = IntegrationStatus.FAILED
                        
                        # Update performance metrics
                        self._update_endpoint_performance(endpoint_id, result.response_time, 
                                                         result.status == EndpointStatus.ACTIVE)
                        
                        results[endpoint_id] = {
                            'status': endpoint.status.value,
                            'response_time': result.response_time,
                            'data_quality_score': result.data_quality_score,
                            'last_tested': datetime.now().isoformat()
                        }
                    else:
                        endpoint.status = IntegrationStatus.FAILED
                        results[endpoint_id] = {
                            'status': 'failed',
                            'error': 'No test results',
                            'last_tested': datetime.now().isoformat()
                        }
                        
                except Exception as e:
                    endpoint.status = IntegrationStatus.FAILED
                    results[endpoint_id] = {
                        'status': 'failed',
                        'error': str(e),
                        'last_tested': datetime.now().isoformat()
                    }
        
        return {
            'total_endpoints': len(self.endpoints),
            'healthy_endpoints': len([r for r in results.values() if r['status'] == 'active']),
            'failed_endpoints': len([r for r in results.values() if r['status'] == 'failed']),
            'results': results,
            'check_date': datetime.now().isoformat()
        }
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'endpoints': [],
            'groups': {},
            'circuit_breakers': {},
            'summary': {
                'total_endpoints': len(self.endpoints),
                'active_endpoints': 0,
                'average_response_time': 0,
                'average_success_rate': 0,
                'average_quality_score': 0
            }
        }
        
        # Endpoint details
        total_response_time = 0
        total_success_rate = 0
        total_quality_score = 0
        
        for endpoint_id, endpoint in self.endpoints.items():
            endpoint_data = {
                'id': endpoint_id,
                'url': endpoint.url,
                'status': endpoint.status.value,
                'priority': endpoint.priority,
                'success_rate': endpoint.success_rate,
                'average_response_time': endpoint.average_response_time,
                'quality_score': endpoint.quality_score,
                'last_tested': endpoint.last_tested.isoformat() if endpoint.last_tested else None,
                'circuit_breaker_state': self.circuit_breakers[endpoint_id]['state']
            }
            
            report['endpoints'].append(endpoint_data)
            
            if endpoint.status == IntegrationStatus.ACTIVE:
                report['summary']['active_endpoints'] += 1
                total_response_time += endpoint.average_response_time
                total_success_rate += endpoint.success_rate
                total_quality_score += endpoint.quality_score
        
        # Calculate averages
        active_count = report['summary']['active_endpoints']
        if active_count > 0:
            report['summary']['average_response_time'] = total_response_time / active_count
            report['summary']['average_success_rate'] = total_success_rate / active_count
            report['summary']['average_quality_score'] = total_quality_score / active_count
        
        # Group information
        for group_name, endpoint_ids in self.endpoint_groups.items():
            active_in_group = len([
                ep_id for ep_id in endpoint_ids 
                if self.endpoints[ep_id].status == IntegrationStatus.ACTIVE
            ])
            
            report['groups'][group_name] = {
                'total_endpoints': len(endpoint_ids),
                'active_endpoints': active_in_group,
                'endpoint_ids': endpoint_ids
            }
        
        # Circuit breaker states
        report['circuit_breakers'] = {k: v['state'] for k, v in self.circuit_breakers.items()}
        
        return report

# Global API router instance
api_router = APIRouter()
