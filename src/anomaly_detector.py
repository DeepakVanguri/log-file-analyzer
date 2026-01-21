import numpy as np
import pandas as pd
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')
from typing import Dict, List

class AnomalyDetector:
    """
    UNIQUE: Simple statistical anomaly detection
    Identifies unusual patterns in log data
    """
    
    def __init__(self, threshold_multiplier: float = 2.0):
        self.threshold_multiplier = threshold_multiplier
        self.features = None
        
    def extract_features(self, log_entries: List[Dict]) -> pd.DataFrame:
        """Extract features for anomaly detection"""
        features = []
        
        for entry in log_entries:
            if 'status' in entry and 'ip' in entry:
                # Convert IP to numerical representation
                ip_parts = entry['ip'].split('.')
                ip_numeric = sum(int(part) * (256 ** i) for i, part in enumerate(reversed(ip_parts[:3])))
                
                feature_vector = [
                    ip_numeric % 1000,  # Simplified IP hash
                    int(entry.get('status', 200)),
                    len(entry.get('url', '')) % 100,
                    hash(entry.get('method', 'GET')) % 100,
                    self._extract_hour(entry.get('timestamp', ''))
                ]
                features.append(feature_vector)
        
        if features:
            self.features = pd.DataFrame(features, columns=[
                'ip_hash', 'status_code', 'url_length', 
                'method_hash', 'hour'
            ])
        else:
            self.features = pd.DataFrame()
        
        return self.features
    
    def detect_anomalies(self, features: pd.DataFrame) -> np.ndarray:
        """Detect anomalies in log data using statistical methods"""
        if features.empty:
            return np.array([])
        
        # Calculate z-scores for each feature
        z_scores = pd.DataFrame()
        for column in features.columns:
            if features[column].std() > 0:
                z_scores[column] = np.abs((features[column] - features[column].mean()) / features[column].std())
            else:
                z_scores[column] = 0
        
        # Flag anomalies if any feature exceeds threshold
        anomaly_flags = (z_scores > self.threshold_multiplier).any(axis=1).astype(int)
        return anomaly_flags.values
    
    def _extract_hour(self, timestamp: str) -> int:
        """Extract hour from timestamp"""
        try:
            # Handle different timestamp formats
            if ' ' in timestamp:
                timestamp = timestamp.split()[0]
            
            for fmt in ['%d/%b/%Y:%H:%M:%S', '%Y-%m-%d:%H:%M:%S', '%d-%b-%Y:%H:%M:%S']:
                try:
                    dt = datetime.strptime(timestamp, fmt)
                    return dt.hour
                except:
                    continue
            return 0
        except:
            return 0
    
    def get_anomaly_report(self, log_entries: List[Dict], anomalies: np.ndarray) -> pd.DataFrame:
        """Generate anomaly report"""
        report_data = []
        
        for i, (entry, is_anomaly) in enumerate(zip(log_entries, anomalies)):
            if is_anomaly:
                report_data.append({
                    'line_number': entry.get('line_number', i),
                    'ip': entry.get('ip', 'unknown'),
                    'status': entry.get('status', '000'),
                    'method': entry.get('method', 'UNKNOWN'),
                    'url': entry.get('url', '')[:50],
                    'timestamp': entry.get('timestamp', ''),
                    'anomaly_type': 'Statistical Outlier'
                })
        
        return pd.DataFrame(report_data)

# Test function
if __name__ == "__main__":
    detector = AnomalyDetector()
    print("Anomaly detector initialized successfully!")