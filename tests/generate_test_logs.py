import random
from datetime import datetime, timedelta
import os
from pathlib import Path

def generate_sample_logs(file_path: str, num_lines: int = 50000):
    """Generate realistic test log data"""
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    ips = [f"192.168.{i//256}.{i%256}" for i in range(1, 101)]
    methods = ['GET', 'POST', 'PUT', 'DELETE', 'HEAD']
    urls = ['/api/users', '/dashboard', '/login', '/products', '/admin', 
            '/images/logo.png', '/css/style.css', '/js/app.js', '/api/data', '/contact']
    status_codes = [200, 200, 200, 200, 200, 200, 200, 404, 500, 403, 400, 401, 502]
    
    print(f"Generating {num_lines:,} log entries...")
    
    with open(file_path, 'w') as f:
        start_time = datetime.now() - timedelta(days=1)
        
        for i in range(num_lines):
            if i % 10000 == 0 and i > 0:
                print(f"  Generated {i:,} lines...")
            
            # Generate timestamp with some randomness
            time_offset = i * random.uniform(0.5, 2.0)
            timestamp = (start_time + timedelta(seconds=time_offset)).strftime('%d/%b/%Y:%H:%M:%S')
            
            # Choose random values
            ip = random.choice(ips)
            method = random.choice(methods)
            url = random.choice(urls)
            
            # Weight status codes: mostly 200, some errors
            if random.random() < 0.95:  # 95% success rate
                status = 200
            else:
                status = random.choice([404, 500, 403, 400, 401])
            
            # Add some error patterns for anomaly detection
            if i % 100 == 0:  # Every 100th request from suspicious IP
                ip = '10.0.0.99'
                status = 403
            
            if i % 500 == 0:  # Every 500th is a server error
                status = 500
            
            if i % 1000 == 0:  # Every 1000th is a not found
                status = 404
                url = '/admin/secret'
            
            # Generate random bytes transferred
            bytes_sent = random.randint(200, 10000) if status == 200 else random.randint(0, 500)
            
            # Create log line in combined format
            log_line = f'{ip} - - [{timestamp} +0000] "{method} {url} HTTP/1.1" {status} {bytes_sent}\n'
            f.write(log_line)
    
    print(f"✅ Generated {num_lines:,} log entries in {file_path}")
    print(f"File size: {os.path.getsize(file_path) / 1024 / 1024:.2f} MB")

def generate_small_test_logs(file_path: str = "data/test_logs_small.txt", num_lines: int = 1000):
    """Generate a small test file for quick testing"""
    return generate_sample_logs(file_path, num_lines)

if __name__ == "__main__":
    # Create data directory
    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(exist_ok=True)
    
    # Generate small test file for quick testing
    small_file = data_dir / "test_logs_small.txt"
    generate_small_test_logs(str(small_file), 1000)
    
    # Generate larger test file
    large_file = data_dir / "test_logs_large.txt"
    generate_sample_logs(str(large_file), 50000)
    
    print("\nTest files generated successfully!")
    print(f"1. Small test file: {small_file} (1,000 lines)")
    print(f"2. Large test file: {large_file} (50,000 lines)")
    print("\nTo test the analyzer, run:")
    print(f"  python main.py {small_file} --visualize")
    print(f"  python main.py {large_file} --detect-anomalies --format html")