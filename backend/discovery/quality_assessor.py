# API quality evaluation for FinPulse India
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import logging
import statistics
from dataclasses import dataclass
from enum import Enum
import json
import re
from backend.discovery.endpoint_tester import EndpointTestResult, EndpointStatus

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QualityGrade(Enum):
    EXCELLENT = "A+"
    GOOD = "A"
    FAIR = "B"
    POOR = "C"
    VERY_POOR = "D"
    FAILED = "F"

@dataclass
class QualityMetrics:
    """Comprehensive API quality metrics"""
    overall_score: float
    grade: QualityGrade
    reliability_score: float
    performance_score: float
    data_quality_score: float
    documentation_score: float
    security_score: float
    usability_score: float
    assessment_date: datetime
    recommendations: List[str]
    detailed_metrics: Dict[str, Any]

class APIQualityAssessor:
    """Intelligent API quality assessment using ML-based scoring"""
    
    def __init__(self):
        # Quality assessment weights
        self.quality_weights = {
            'reliability': 0.25,
            'performance': 0.20, 
            'data_quality': 0.25,
            'documentation': 0.10,
            'security': 0.10,
            'usability': 0.10
        }
        
        # Performance benchmarks (in seconds)
        self.performance_benchmarks = {
            'excellent': 0.5,
            'good': 1.0,
            'fair': 2.0,
            'poor': 5.0
        }
        
        # Reliability benchmarks (success rate)
        self.reliability_benchmarks = {
            'excellent': 0.98,
            'good': 0.95,
            'fair': 0.85,
            'poor': 0.70
        }
        
        # Data quality patterns for financial APIs
        self.financial_data_patterns = {
            'required_fields': ['symbol', 'price', 'value', 'data', 'close', 'open'],
            'temporal_fields': ['date', 'time', 'timestamp', 'updated_at', 'created_at'],
            'market_fields': ['volume', 'high', 'low', 'change', 'percent_change'],
            'company_fields': ['name', 'sector', 'industry', 'market_cap'],
            'news_fields': ['title', 'content', 'summary', 'published', 'source']
        }
    
    def _calculate_reliability_score(self, test_results: List[EndpointTestResult]) -> Tuple[float, Dict[str, Any]]:
        """Calculate reliability score based on test results"""
        if not test_results:
            return 0.0, {'error': 'No test results available'}
        
        # Calculate success rate
        successful_tests = [r for r in test_results if r.status == EndpointStatus.ACTIVE]
        success_rate = len(successful_tests) / len(test_results)
        
        # Calculate uptime (based on error patterns)
        error_tests = [r for r in test_results if r.status == EndpointStatus.ERROR]
        rate_limited_tests = [r for r in test_results if r.status == EndpointStatus.RATE_LIMITED]
        
        # Penalize for different types of failures
        error_penalty = len(error_tests) / len(test_results) * 0.3
        rate_limit_penalty = len(rate_limited_tests) / len(test_results) * 0.1
        
        # Calculate consistency (low variance in response times)
        if successful_tests:
            response_times = [r.response_time for r in successful_tests]
            if len(response_times) > 1:
                consistency = 1.0 - min(np.std(response_times) / np.mean(response_times), 1.0)
            else:
                consistency = 1.0
        else:
            consistency = 0.0
        
        # Combined reliability score
        reliability_score = (success_rate * 0.6 + consistency * 0.4) - error_penalty - rate_limit_penalty
        reliability_score = max(0.0, min(1.0, reliability_score))
        
        details = {
            'success_rate': success_rate,
            'consistency_score': consistency,
            'error_rate': len(error_tests) / len(test_results),
            'rate_limit_rate': len(rate_limited_tests) / len(test_results),
            'total_tests': len(test_results)
        }
        
        return reliability_score, details
    
    def _calculate_performance_score(self, test_results: List[EndpointTestResult]) -> Tuple[float, Dict[str, Any]]:
        """Calculate performance score based on response times"""
        successful_tests = [r for r in test_results if r.status == EndpointStatus.ACTIVE]
        
        if not successful_tests:
            return 0.0, {'error': 'No successful tests for performance analysis'}
        
        response_times = [r.response_time for r in successful_tests]
        avg_response_time = statistics.mean(response_times)
        median_response_time = statistics.median(response_times)
        p95_response_time = np.percentile(response_times, 95)
        
        # Score based on average response time
        if avg_response_time <= self.performance_benchmarks['excellent']:
            time_score = 1.0
        elif avg_response_time <= self.performance_benchmarks['good']:
            time_score = 0.8
        elif avg_response_time <= self.performance_benchmarks['fair']:
            time_score = 0.6
        elif avg_response_time <= self.performance_benchmarks['poor']:
            time_score = 0.4
        else:
            time_score = 0.2
        
        # Penalize high variance (inconsistent performance)
        if len(response_times) > 1:
            variance_penalty = min(np.std(response_times) / avg_response_time * 0.2, 0.3)
        else:
            variance_penalty = 0.0
        
        performance_score = max(0.0, time_score - variance_penalty)
        
        details = {
            'average_response_time': avg_response_time,
            'median_response_time': median_response_time,
            'p95_response_time': p95_response_time,
            'response_time_variance': np.var(response_times) if len(response_times) > 1 else 0,
            'benchmark_category': self._get_performance_category(avg_response_time)
        }
        
        return performance_score, details
    
    def _get_performance_category(self, avg_time: float) -> str:
        """Get performance category based on average response time"""
        for category, threshold in self.performance_benchmarks.items():
            if avg_time <= threshold:
                return category
        return 'very_poor'
    
    def _calculate_data_quality_score(self, test_results: List[EndpointTestResult]) -> Tuple[float, Dict[str, Any]]:
        """Calculate data quality score based on response content"""
        successful_tests = [r for r in test_results if r.status == EndpointStatus.ACTIVE]
        
        if not successful_tests:
            return 0.0, {'error': 'No successful tests for data quality analysis'}
        
        data_quality_scores = [r.data_quality_score for r in successful_tests]
        avg_data_quality = statistics.mean(data_quality_scores)
        
        # Additional analysis based on response characteristics
        json_responses = [r for r in successful_tests if r.is_json]
        json_rate = len(json_responses) / len(successful_tests)
        
        # Check for consistent data structure
        consistent_structure = True
        response_sizes = [r.response_size for r in successful_tests if r.response_size > 0]
        if len(response_sizes) > 1:
            size_variance = np.var(response_sizes)
            avg_size = np.mean(response_sizes)
            if size_variance / avg_size > 0.5:  # High variance in response sizes
                consistent_structure = False
        
        # Combine scores
        structure_bonus = 0.1 if consistent_structure else 0.0
        json_bonus = json_rate * 0.1
        
        data_quality_score = min(1.0, avg_data_quality + structure_bonus + json_bonus)
        
        details = {
            'average_data_quality': avg_data_quality,
            'json_response_rate': json_rate,
            'consistent_structure': consistent_structure,
            'average_response_size': statistics.mean(response_sizes) if response_sizes else 0
        }
        
        return data_quality_score, details
    
    def _calculate_security_score(self, test_results: List[EndpointTestResult], api_url: str) -> Tuple[float, Dict[str, Any]]:
        """Calculate security score based on various factors"""
        score = 0.0
        details = {}
        
        # HTTPS usage
        if api_url.startswith('https://'):
            score += 0.4
            details['https_enabled'] = True
        else:
            details['https_enabled'] = False
        
        # Rate limiting headers presence
        rate_limit_headers_found = False
        for result in test_results:
            if result.rate_limit_headers:
                rate_limit_headers_found = True
                break
        
        if rate_limit_headers_found:
            score += 0.3
            details['rate_limiting'] = True
        else:
            details['rate_limiting'] = False
        
        # Check for common security headers (would need actual header analysis)
        # For now, give a base score for APIs that respond successfully
        if any(r.status == EndpointStatus.ACTIVE for r in test_results):
            score += 0.2
        
        # Authentication requirements (inferred from 401 responses)
        auth_required = any(r.status_code == 401 for r in test_results)
        if auth_required:
            score += 0.1
            details['authentication_required'] = True
        else:
            details['authentication_required'] = False
        
        details['security_score_breakdown'] = {
            'https_bonus': 0.4 if details['https_enabled'] else 0,
            'rate_limit_bonus': 0.3 if details['rate_limiting'] else 0,
            'response_bonus': 0.2 if any(r.status == EndpointStatus.ACTIVE for r in test_results) else 0,
            'auth_bonus': 0.1 if details['authentication_required'] else 0
        }
        
        return min(1.0, score), details
    
    def _calculate_usability_score(self, test_results: List[EndpointTestResult]) -> Tuple[float, Dict[str, Any]]:
        """Calculate usability score based on API friendliness"""
        score = 0.0
        details = {}
        
        # JSON responses are more usable
        successful_tests = [r for r in test_results if r.status == EndpointStatus.ACTIVE]
        if successful_tests:
            json_rate = len([r for r in successful_tests if r.is_json]) / len(successful_tests)
            score += json_rate * 0.3
            details['json_response_rate'] = json_rate
        
        # Consistent response times are more usable
        if len(successful_tests) > 1:
            response_times = [r.response_time for r in successful_tests]
            consistency = 1.0 - min(np.std(response_times) / np.mean(response_times), 1.0)
            score += consistency * 0.3
            details['response_consistency'] = consistency
        
        # Error handling quality
        error_tests = [r for r in test_results if r.status == EndpointStatus.ERROR]
        if error_tests:
            # Check if errors have meaningful status codes
            meaningful_errors = [r for r in error_tests if r.status_code in [400, 401, 403, 404, 429, 500]]
            error_quality = len(meaningful_errors) / len(error_tests) if error_tests else 0
            score += error_quality * 0.2
            details['error_handling_quality'] = error_quality
        
        # Data richness (higher data quality indicates better usability)
        if successful_tests:
            avg_data_quality = statistics.mean([r.data_quality_score for r in successful_tests])
            score += avg_data_quality * 0.2
            details['data_richness'] = avg_data_quality
        
        return min(1.0, score), details
    
    def _generate_recommendations(self, metrics: Dict[str, Any]) -> List[str]:
        """Generate improvement recommendations based on metrics"""
        recommendations = []
        
        # Reliability recommendations
        if metrics['reliability']['score'] < 0.8:
            if metrics['reliability']['details']['success_rate'] < 0.9:
                recommendations.append("Improve API reliability - success rate is below 90%")
            if metrics['reliability']['details']['error_rate'] > 0.1:
                recommendations.append("Reduce error rate - implement better error handling")
        
        # Performance recommendations
        if metrics['performance']['score'] < 0.7:
            avg_time = metrics['performance']['details']['average_response_time']
            if avg_time > 2.0:
                recommendations.append(f"Optimize response time - currently {avg_time:.2f}s, target <2s")
        
        # Data quality recommendations
        if metrics['data_quality']['score'] < 0.6:
            if metrics['data_quality']['details']['json_response_rate'] < 0.8:
                recommendations.append("Increase JSON response rate for better data consistency")
            if not metrics['data_quality']['details']['consistent_structure']:
                recommendations.append("Improve data structure consistency across responses")
        
        # Security recommendations
        if metrics['security']['score'] < 0.7:
            if not metrics['security']['details']['https_enabled']:
                recommendations.append("Enable HTTPS for secure data transmission")
            if not metrics['security']['details']['rate_limiting']:
                recommendations.append("Implement rate limiting to prevent abuse")
        
        # General recommendations
        if len(recommendations) == 0:
            recommendations.append("API quality is good - continue monitoring performance")
        
        return recommendations
    
    def _calculate_grade(self, overall_score: float) -> QualityGrade:
        """Convert overall score to letter grade"""
        if overall_score >= 0.9:
            return QualityGrade.EXCELLENT
        elif overall_score >= 0.8:
            return QualityGrade.GOOD
        elif overall_score >= 0.7:
            return QualityGrade.FAIR
        elif overall_score >= 0.6:
            return QualityGrade.POOR
        elif overall_score >= 0.4:
            return QualityGrade.VERY_POOR
        else:
            return QualityGrade.FAILED
    
    def assess_api_quality(self, api_url: str, test_results: List[EndpointTestResult], 
                          documentation_url: str = None) -> QualityMetrics:
        """Comprehensive API quality assessment"""
        if not test_results:
            return QualityMetrics(
                overall_score=0.0,
                grade=QualityGrade.FAILED,
                reliability_score=0.0,
                performance_score=0.0,
                data_quality_score=0.0,
                documentation_score=0.0,
                security_score=0.0,
                usability_score=0.0,
                assessment_date=datetime.now(),
                recommendations=["No test results available for assessment"],
                detailed_metrics={}
            )
        
        # Calculate individual scores
        reliability_score, reliability_details = self._calculate_reliability_score(test_results)
        performance_score, performance_details = self._calculate_performance_score(test_results)
        data_quality_score, data_quality_details = self._calculate_data_quality_score(test_results)
        security_score, security_details = self._calculate_security_score(test_results, api_url)
        usability_score, usability_details = self._calculate_usability_score(test_results)
        
        # Documentation score (simplified - would need actual documentation analysis)
        documentation_score = 0.5 if documentation_url else 0.2
        
        # Calculate overall weighted score
        overall_score = (
            reliability_score * self.quality_weights['reliability'] +
            performance_score * self.quality_weights['performance'] +
            data_quality_score * self.quality_weights['data_quality'] +
            documentation_score * self.quality_weights['documentation'] +
            security_score * self.quality_weights['security'] +
            usability_score * self.quality_weights['usability']
        )
        
        # Compile detailed metrics
        detailed_metrics = {
            'reliability': {'score': reliability_score, 'details': reliability_details},
            'performance': {'score': performance_score, 'details': performance_details},
            'data_quality': {'score': data_quality_score, 'details': data_quality_details},
            'security': {'score': security_score, 'details': security_details},
            'usability': {'score': usability_score, 'details': usability_details},
            'documentation': {'score': documentation_score, 'url': documentation_url},
            'weights_used': self.quality_weights,
            'assessment_metadata': {
                'total_tests': len(test_results),
                'test_period': {
                    'start': min(r.timestamp for r in test_results).isoformat(),
                    'end': max(r.timestamp for r in test_results).isoformat()
                }
            }
        }
        
        # Generate recommendations
        recommendations = self._generate_recommendations(detailed_metrics)
        
        # Determine grade
        grade = self._calculate_grade(overall_score)
        
        return QualityMetrics(
            overall_score=overall_score,
            grade=grade,
            reliability_score=reliability_score,
            performance_score=performance_score,
            data_quality_score=data_quality_score,
            documentation_score=documentation_score,
            security_score=security_score,
            usability_score=usability_score,
            assessment_date=datetime.now(),
            recommendations=recommendations,
            detailed_metrics=detailed_metrics
        )
    
    def compare_apis(self, api_assessments: List[Tuple[str, QualityMetrics]]) -> Dict[str, Any]:
        """Compare multiple API assessments and rank them"""
        if not api_assessments:
            return {'error': 'No API assessments provided'}
        
        # Sort by overall score
        ranked_apis = sorted(api_assessments, key=lambda x: x[1].overall_score, reverse=True)
        
        comparison = {
            'ranking': [],
            'best_performers': {
                'reliability': max(api_assessments, key=lambda x: x[1].reliability_score),
                'performance': max(api_assessments, key=lambda x: x[1].performance_score),
                'data_quality': max(api_assessments, key=lambda x: x[1].data_quality_score),
                'security': max(api_assessments, key=lambda x: x[1].security_score),
                'usability': max(api_assessments, key=lambda x: x[1].usability_score)
            },
            'summary_stats': {
                'total_apis': len(api_assessments),
                'average_score': statistics.mean([x[1].overall_score for x in api_assessments]),
                'score_distribution': {}
            },
            'comparison_date': datetime.now().isoformat()
        }
        
        # Build ranking with scores
        for i, (api_url, metrics) in enumerate(ranked_apis):
            comparison['ranking'].append({
                'rank': i + 1,
                'api_url': api_url,
                'overall_score': metrics.overall_score,
                'grade': metrics.grade.value,
                'key_strengths': [],  # Could be enhanced with specific analysis
                'key_weaknesses': metrics.recommendations[:3]  # Top 3 recommendations
            })
        
        # Grade distribution
        for _, metrics in api_assessments:
            grade = metrics.grade.value
            comparison['summary_stats']['score_distribution'][grade] = \
                comparison['summary_stats']['score_distribution'].get(grade, 0) + 1
        
        return comparison

# Global quality assessor instance
quality_assessor = APIQualityAssessor()
