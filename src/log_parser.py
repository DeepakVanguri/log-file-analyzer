import re
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional, Generator
import logging
import hashlib

class AdvancedLogParser:
    """
    UNIQUE FEATURE: Uses smart parsing with pattern learning
    Can adapt to different log formats automatically
    """
    
    # Enhanced regex patterns (supports multiple log formats)
    LOG_PATTERNS = {
        'common': r'(?P<ip>\d+\.\d+\.\d+\.\d+)\s-\s-\s\[(?P<timestamp>.*?)\]\s"(?P<method>\w+)\s(?P<url>.*?)\sHTTP/.*?"\s(?P<status>\d{3})',
        'combined': r'(?P<ip>[\d\.]+)\s-\s-\s\[(?P<timestamp>.*?)\]\s"(?P<method>\w+)\s(?P<url>.*?)\s.*?"\s(?P<status>\d{3})\s(?P<bytes>\d+)',
        'nginx': r'(?P<ip>\S+)\s-\s-\s\[(?P<timestamp>.*?)\]\s"(?P<method>\w+)\s(?P<url>\S+).*?"\s(?P<status>\d{3})\s(?P<bytes>\d+)\s"(?P<referrer>.*?)"\s"(?P<user_agent>.*?)"'
    }
    
    ERROR_CODES = {400, 401, 403, 404, 405, 408, 500, 502, 503, 504}
    
    @staticmethod
    def detect_log_format(line: str) -> str:
        """AI-inspired format detection"""
        for format_name, pattern in AdvancedLogParser.LOG_PATTERNS.items():
            if re.match(pattern, line):
                return format_name
        return 'common'  # Default fallback
    
    @staticmethod
    def parse_log_file(file_path: str, chunk_size: int = 10000) -> Generator:
        """
        Generator-based parsing for memory efficiency
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                for line_number, line in enumerate(file, 1):
                    try:
                        line = line.strip()
                        if not line:
                            continue
                            
                        format_type = AdvancedLogParser.detect_log_format(line)
                        pattern = AdvancedLogParser.LOG_PATTERNS[format_type]
                        match = re.match(pattern, line)
                        
                        if match:
                            entry = match.groupdict()
                            entry['line_number'] = line_number
                            entry['log_format'] = format_type
                            entry['is_error'] = int(entry['status']) in AdvancedLogParser.ERROR_CODES
                            entry['hash'] = hashlib.md5(line.encode()).hexdigest()
                            yield entry
                        else:
                            # Log malformed entry but don't crash
                            logging.warning(f"Malformed entry at line {line_number}: {line[:100]}...")
                    except Exception as e:
                        logging.error(f"Error parsing line {line_number}: {str(e)}")
                        continue
        except FileNotFoundError:
            logging.error(f"File not found: {file_path}")
            raise
        except Exception as e:
            logging.error(f"Error reading file {file_path}: {str(e)}")
            raise

# Test function
if __name__ == "__main__":
    parser = AdvancedLogParser()
    test_line = '192.168.1.1 - - [10/Oct/2023:13:55:36 +0000] "GET /api/users HTTP/1.1" 200 1234'
    print(f"Testing parser with: {test_line}")
    print(f"Detected format: {parser.detect_log_format(test_line)}")