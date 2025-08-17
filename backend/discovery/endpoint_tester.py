# API endpoint testing for FinPulse India
import aiohttp
import asyncio
import time
import json
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import logging
from urllib.parse import urljoin, urlparse
from dataclasses import dataclass
from enum import Enum
import statistics
import ssl

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EndpointStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"
    RATE_LIMITED = "rate_limited"
    DEPRECATED = "deprecated"

@dataclass
class EndpointTestResult:
    """Result of an endpoint test"""
    url: str
    method: str
    status_code: int
    response_time: float
    response_size: int
    content_type: str
    is_json: bool
    has_data: bool
    error_message: Optional[str]
    timestamp: datetime
    status: EndpointStatus
    data_quality_score: float
    rate_limit_headers: Dict[str, str]

class EndpointTester:
    """Intelligent API endpoint testing with performance monitoring"""
    
    def __init__(self, timeout: int = 30, max_concurrent: int = 5):
        self.timeout = timeout
        self.max_concurrent = max_concurrent
        self.test_history = {}  # {endpoint_url: [TestResult]}
        self.session = None
        
        # Common financial data patterns
        self.data_patterns = {
            'stock_price': [r'price', r'close', r'last.*price', r'current.*price'],
            'market_data': [r'volume', r'high', r'low', r'open'],
            'company_info': [r'name', r'symbol', r'sector', r'industry'],
            'financial_metrics': [r'pe.*ratio', r'market.*cap', r'dividend', r'eps'],
            'news': [r'title', r'headline', r'content', r'summary', r'published'],
            'timestamp': [r'date', r'time', r'timestamp', r'updated']
        }
        
        # Rate limiting patterns
        self.rate_limit_headers = [
            'x-ratelimit-limit',
            'x-ratelimit-remaining', 
            'x-ratelimit-reset',
            'retry-after',
            'x-rate-limit-limit',
            'x-rate-limit-remaining'
        ]
    
    async def __aenter__(self):
        """Async context manager entry"""
        connector = aiohttp.TCPConnector(
            limit=self.max_concurrent,
            limit_per_host=self.max_concurrent,
            ssl=ssl.create_default_context()
        )
        
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=aiohttp.ClientTimeout(total=self.timeout),
            headers={
                'User-Agent': 'FinPulse-India/1.0 (API Discovery Bot)'
            }
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    def _extract_rate_limit_info(self, headers: Dict[str, str]) -> Dict[str, str]:
        """Extract rate limiting information from headers"""
        rate_info = {}
        for header, value in headers.items():
            header_lower = header.lower()
            if header_lower in self.rate_limit_headers:
                rate_info[header_lower] = str(value)
        return rate_info
    
    def _analyze_data_quality(self, data: Any) -> float:
        """Analyze the quality of returned data"""
        if not data:
            return 0.0
        
        score = 0.0
        max_score = 1.0
        
        try:
            if isinstance(data, dict):
                # Check for financial data patterns
                data_str = json.dumps(data).lower()
                
                pattern_scores = []
                for category, patterns in self.data_patterns.items():
                    category_score = 0
                    for pattern in patterns:
                        if re.search(pattern, data_str):
                            category_score += 1
                    if patterns:
                        pattern_scores.append(category_score / len(patterns))
                
                if pattern_scores:
                    score += sum(pattern_scores) / len(pattern_scores) * 0.5
                
                # Check data completeness
                if len(data) > 0:
                    score += 0.2
                
                # Check for nested structure (indicates rich data)
                if any(isinstance(v, (dict, list)) for v in data.values()):
                    score += 0.2
                
                # Check for required fields
                if any(key in data_str for key in ['symbol', 'price', 'value', 'data']):
                    score += 0.1
                    
            elif isinstance(data, list) and data:
                score += 0.3  # Non-empty array
                if isinstance(data[0], dict):
                    score += 0.2  # Array of objects
            
            return min(score, max_score)
            
        except Exception as e:
            logger.warning(f"Error analyzing data quality: {e}")
            return 0.1  # Minimal score for any data
    
    async def _test_endpoint(self, url: str, method: str = 'GET', 
                           params: Dict[str, str] = None,
                           headers: Dict[str, str] = None) -> EndpointTestResult:
        """Test a single endpoint"""
        start_time = time.time()
        
        try:
            if not self.session:
                raise RuntimeError("Session not initialized. Use async context manager.")
            
            # Prepare request
            request_headers = headers or {}
            request_params = params or {}
            
            # Make request
            async with self.session.request(
                method=method.upper(),
                url=url,
                params=request_params,
                headers=request_headers
            ) as response:
                
                response_time = time.time() - start_time
                content_type = response.headers.get('content-type', '')
                response_size = int(response.headers.get('content-length', '0'))
                
                # Extract rate limiting info
                rate_limit_info = self._extract_rate_limit_info(dict(response.headers))
                
                # Try to get response data
                try:
                    if 'application/json' in content_type:
                        data = await response.json()
                        is_json = True
                    else:
                        data = await response.text()
                        is_json = False
                        # Try to parse as JSON even if content-type is wrong
                        try:
                            data = json.loads(data)
                            is_json = True
                        except:
                            pass
                except Exception as e:
                    data = None
                    is_json = False
                    logger.warning(f"Failed to parse response from {url}: {e}")
                
                # Analyze data quality
                data_quality_score = self._analyze_data_quality(data)
                has_data = data is not None and (len(str(data)) > 10 if data else False)
                
                # Determine status
                if response.status == 200:
                    if has_data and data_quality_score > 0.1:
                        status = EndpointStatus.ACTIVE
                    else:
                        status = EndpointStatus.INACTIVE
                elif response.status == 429:
                    status = EndpointStatus.RATE_LIMITED
                elif response.status >= 400:
                    status = EndpointStatus.ERROR
                else:
                    status = EndpointStatus.INACTIVE
                
                return EndpointTestResult(
                    url=url,
                    method=method,
                    status_code=response.status,
                    response_time=response_time,
                    response_size=response_size or len(str(data)) if data else 0,
                    content_type=content_type,
                    is_json=is_json,
                    has_data=has_data,
                    error_message=None,
                    timestamp=datetime.now(),
                    status=status,
                    data_quality_score=data_quality_score,
                    rate_limit_headers=rate_limit_info
                )
                
        except asyncio.TimeoutError:
            return EndpointTestResult(
                url=url,
                method=method,
                status_code=0,
                response_time=time.time() - start_time,
                response_size=0,
                content_type='',
                is_json=False,
                has_data=False,
                error_message='Request timeout',
                timestamp=datetime.now(),
                status=EndpointStatus.ERROR,
                data_quality_score=0.0,
                rate_limit_headers={}
            )
        except Exception as e:
            return EndpointTestResult(
                url=url,
                method=method,
                status_code=0,
                response_time=time.time() - start_time,
                response_size=0,
                content_type='',
                is_json=False,
                has_data=False,
                error_message=str(e),
                timestamp=datetime.now(),
                status=EndpointStatus.ERROR,
                data_quality_score=0.0,
                rate_limit_headers={}
            )
    
    async def test_multiple_endpoints(self, endpoints: List[Dict[str, Any]]) -> List[EndpointTestResult]:
        """Test multiple endpoints concurrently"""
        semaphore = asyncio.Semaphore(self.max_concurrent)
        
        async def test_with_semaphore(endpoint_config):
            async with semaphore:
                return await self._test_endpoint(
                    url=endpoint_config['url'],
                    method=endpoint_config.get('method', 'GET'),
                    params=endpoint_config.get('params', {}),
                    headers=endpoint_config.get('headers', {})
                )
        
        tasks = [test_with_semaphore(config) for config in endpoints]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions and log them
        valid_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Error testing endpoint {endpoints[i]['url']}: {result}")
            else:
                valid_results.append(result)
                # Store in history
                url = result.url
                if url not in self.test_history:
                    self.test_history[url] = []
                self.test_history[url].append(result)
                
                # Keep only last 100 results per endpoint
                if len(self.test_history[url]) > 100:
                    self.test_history[url] = self.test_history[url][-100:]
        
        return valid_results
    
    def get_endpoint_stats(self, url: str) -> Optional[Dict[str, Any]]:
        """Get historical statistics for an endpoint"""
        if url not in self.test_history or not self.test_history[url]:
            return None
        
        results = self.test_history[url]
        recent_results = [r for r in results if r.timestamp > datetime.now() - timedelta(hours=24)]
        
        if not recent_results:
            recent_results = results[-10:]  # Last 10 if no recent data
        
        success_results = [r for r in recent_results if r.status == EndpointStatus.ACTIVE]
        
        stats = {
            'url': url,
            'total_tests': len(recent_results),
            'successful_tests': len(success_results),
            'success_rate': len(success_results) / len(recent_results) if recent_results else 0,
            'average_response_time': statistics.mean([r.response_time for r in recent_results]),
            'median_response_time': statistics.median([r.response_time for r in recent_results]),
            'average_data_quality': statistics.mean([r.data_quality_score for r in recent_results]),
            'last_test': recent_results[-1].timestamp.isoformat() if recent_results else None,
            'status_distribution': {},
            'rate_limited_count': len([r for r in recent_results if r.status == EndpointStatus.RATE_LIMITED])
        }
        
        # Calculate status distribution
        for result in recent_results:
            status = result.status.value
            stats['status_distribution'][status] = stats['status_distribution'].get(status, 0) + 1
        
        return stats
    
    def generate_endpoint_report(self, urls: List[str] = None) -> Dict[str, Any]:
        """Generate a comprehensive report of endpoint performance"""
        if urls is None:
            urls = list(self.test_history.keys())
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'total_endpoints': len(urls),
            'endpoints': []
        }
        
        for url in urls:
            stats = self.get_endpoint_stats(url)
            if stats:
                report['endpoints'].append(stats)
        
        # Calculate overall statistics
        if report['endpoints']:
            report['overall_stats'] = {
                'average_success_rate': statistics.mean([ep['success_rate'] for ep in report['endpoints']]),
                'average_response_time': statistics.mean([ep['average_response_time'] for ep in report['endpoints']]),
                'average_data_quality': statistics.mean([ep['average_data_quality'] for ep in report['endpoints']]),
                'healthy_endpoints': len([ep for ep in report['endpoints'] if ep['success_rate'] > 0.8]),
                'problematic_endpoints': len([ep for ep in report['endpoints'] if ep['success_rate'] < 0.5])
            }
        
        return report

# Global endpoint tester instance
endpoint_tester = EndpointTester()
