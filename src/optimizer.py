import time
import functools
import psutil
import os
from typing import Callable

class PerformanceMonitor:
    """Monitor and optimize performance"""
    
    @staticmethod
    def timeit(func: Callable):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.perf_counter()
            result = func(*args, **kwargs)
            end_time = time.perf_counter()
            elapsed = end_time - start_time
            print(f"⏱️ {func.__name__} took {elapsed:.4f} seconds")
            return result
        return wrapper
    
    @staticmethod
    def memory_usage():
        """Get current memory usage"""
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        return {
            'rss_mb': memory_info.rss / 1024 / 1024,
            'vms_mb': memory_info.vms / 1024 / 1024,
            'percent': process.memory_percent()
        }
    
    @staticmethod
    def system_info():
        """Get system information"""
        return {
            'cpu_count': psutil.cpu_count(),
            'cpu_percent': psutil.cpu_percent(interval=0.1),
            'total_memory_gb': psutil.virtual_memory().total / 1024 / 1024 / 1024,
            'available_memory_gb': psutil.virtual_memory().available / 1024 / 1024 / 1024,
            'memory_percent': psutil.virtual_memory().percent
        }
    
    @staticmethod
    def print_performance_summary(func_name: str, elapsed_time: float, 
                                 item_count: int = None):
        """Print formatted performance summary"""
        print("\n" + "="*50)
        print("📊 PERFORMANCE SUMMARY")
        print("="*50)
        print(f"Function: {func_name}")
        print(f"Execution Time: {elapsed_time:.4f} seconds")
        
        if item_count:
            items_per_sec = item_count / elapsed_time if elapsed_time > 0 else 0
            print(f"Items Processed: {item_count:,}")
            print(f"Processing Speed: {items_per_sec:,.0f} items/second")
        
        memory = PerformanceMonitor.memory_usage()
        print(f"Memory Usage: {memory['rss_mb']:.2f} MB")
        
        system = PerformanceMonitor.system_info()
        print(f"CPU Usage: {system['cpu_percent']:.1f}%")
        print(f"Available Memory: {system['available_memory_gb']:.2f} GB")
        print("="*50)

# Test function
if __name__ == "__main__":
    print("Performance Monitor Test")
    print(f"Memory Usage: {PerformanceMonitor.memory_usage()}")
    print(f"System Info: {PerformanceMonitor.system_info()}")