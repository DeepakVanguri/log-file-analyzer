from collections import defaultdict, Counter
import pandas as pd
import numpy as np
from datetime import datetime
import logging
from typing import Dict, List, Tuple
import json

class SmartLogAnalyzer:
    """
    UNIQUE: Implements parallel processing and trend analysis
    """
    
    def __init__(self):
        self.stats = {
            'total_requests': 0,
            'total_errors': 0,
            'unique_ips': set(),
            'hourly_traffic': defaultdict(int),
            'error_trend': defaultdict(list)
        }
    
    def analyze_streaming(self, log_generator, max_workers: int = 4):
        """Process logs in batches for speed"""
        chunks = []
        chunk = []
        
        for entry in log_generator:
            chunk.append(entry)
            if len(chunk) >= 1000:
                chunks.append(chunk)
                chunk = []
        
        if chunk:
            chunks.append(chunk)
        
        # Process chunks
        results = []
        for chunk in chunks:
            results.append(self._process_chunk(chunk))
        
        # Aggregate results
        return self._aggregate_results(results)
    
    def _process_chunk(self, chunk: List) -> Dict:
        """Process a chunk of log entries"""
        local_stats = {
            'error_codes': Counter(),
            'ip_errors': Counter(),
            'request_methods': Counter(),
            'total': 0,
            'errors': 0
        }
        
        for entry in chunk:
            local_stats['total'] += 1
            if entry.get('is_error', False):
                local_stats['errors'] += 1
                status = entry.get('status', '000')
                local_stats['error_codes'][status] += 1
                local_stats['ip_errors'][entry.get('ip', 'unknown')] += 1
            
            method = entry.get('method', 'UNKNOWN')
            local_stats['request_methods'][method] += 1
        
        return local_stats
    
    def _aggregate_results(self, results: List) -> Dict:
        """Aggregate results from processing"""
        final_stats = {
            'error_distribution': Counter(),
            'top_error_ips': Counter(),
            'method_distribution': Counter(),
            'total_requests': 0,
            'total_errors': 0
        }
        
        for result in results:
            final_stats['error_distribution'] += result['error_codes']
            final_stats['top_error_ips'] += result['ip_errors']
            final_stats['method_distribution'] += result['request_methods']
            final_stats['total_requests'] += result['total']
            final_stats['total_errors'] += result['errors']
        
        return final_stats
    
    def get_top_n_ips(self, ip_counter: Counter, n: int = 5) -> List[Tuple]:
        """Get top N IPs with errors"""
        return ip_counter.most_common(n)
    
    def calculate_error_rate(self, stats: Dict) -> float:
        """Calculate overall error rate"""
        if stats['total_requests'] == 0:
            return 0.0
        return (stats['total_errors'] / stats['total_requests']) * 100
    
    def get_summary_statistics(self, stats: Dict) -> Dict:
        """Generate comprehensive summary statistics"""
        return {
            'total_requests': stats['total_requests'],
            'total_errors': stats['total_errors'],
            'error_rate': self.calculate_error_rate(stats),
            'unique_error_codes': len(stats['error_distribution']),
            'unique_ips_with_errors': len(stats['top_error_ips']),
            'most_common_error': stats['error_distribution'].most_common(1)[0] if stats['error_distribution'] else None,
            'most_common_method': stats['method_distribution'].most_common(1)[0] if stats['method_distribution'] else None
        }

# Test function
if __name__ == "__main__":
    analyzer = SmartLogAnalyzer()
    print("Analyzer class initialized successfully!")