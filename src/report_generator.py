import json
import pandas as pd
from datetime import datetime
from typing import Dict
import logging
import os

class MultiFormatReportGenerator:
    """
    Generates reports in multiple formats (HTML, JSON, Markdown)
    """
    
    def __init__(self):
        self.report_data = {}
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        os.makedirs("reports", exist_ok=True)
    
    def generate_report(self, analysis_results: Dict, format: str = 'html'):
        """Generate report in specified format"""
        formats = {
            'html': self._generate_html_report,
            'json': self._generate_json_report,
            'markdown': self._generate_markdown_report,
            'txt': self._generate_text_report
        }
        
        if format in formats:
            return formats[format](analysis_results)
        else:
            raise ValueError(f"Unsupported format: {format}. Choose from: {list(formats.keys())}")
    
    def _generate_html_report(self, data: Dict) -> str:
        """Generate beautiful HTML report"""
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Log Analysis Report - {self.timestamp}</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Arial, sans-serif;
                    margin: 0;
                    padding: 20px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                }}
                .container {{
                    max-width: 1200px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 15px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    overflow: hidden;
                }}
                .header {{
                    background: linear-gradient(135deg, #1a2980 0%, #26d0ce 100%);
                    color: white;
                    padding: 40px;
                    text-align: center;
                }}
                .content {{
                    padding: 40px;
                }}
                .metrics-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                    gap: 20px;
                    margin: 30px 0;
                }}
                .metric-card {{
                    background: #f8f9fa;
                    padding: 25px;
                    border-radius: 10px;
                    text-align: center;
                    border-left: 5px solid #667eea;
                    transition: transform 0.3s;
                }}
                .metric-card:hover {{
                    transform: translateY(-5px);
                    box-shadow: 0 10px 20px rgba(0,0,0,0.1);
                }}
                .metric-value {{
                    font-size: 2.5em;
                    font-weight: bold;
                    color: #1a2980;
                    margin: 10px 0;
                }}
                .metric-label {{
                    color: #666;
                    font-size: 0.9em;
                    text-transform: uppercase;
                    letter-spacing: 1px;
                }}
                .table-container {{
                    overflow-x: auto;
                    margin: 30px 0;
                }}
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin: 20px 0;
                }}
                th, td {{
                    padding: 15px;
                    text-align: left;
                    border-bottom: 1px solid #ddd;
                }}
                th {{
                    background-color: #f8f9fa;
                    font-weight: bold;
                    color: #1a2980;
                }}
                tr:hover {{
                    background-color: #f5f5f5;
                }}
                .anomaly-badge {{
                    background: #ff4757;
                    color: white;
                    padding: 5px 10px;
                    border-radius: 20px;
                    font-size: 0.8em;
                    display: inline-block;
                }}
                .footer {{
                    background: #f8f9fa;
                    padding: 20px;
                    text-align: center;
                    color: #666;
                    border-top: 1px solid #ddd;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🛡️ Advanced Log Analysis Report</h1>
                    <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                
                <div class="content">
                    <h2>📊 Executive Summary</h2>
                    
                    <div class="metrics-grid">
                        <div class="metric-card">
                            <div class="metric-value">{data.get('total_requests', 0):,}</div>
                            <div class="metric-label">Total Requests</div>
                        </div>
                        <div class="metric-card">
                            <div class="metric-value">{data.get('total_errors', 0):,}</div>
                            <div class="metric-label">Total Errors</div>
                        </div>
                        <div class="metric-card">
                            <div class="metric-value">{data.get('error_rate', 0):.2f}%</div>
                            <div class="metric-label">Error Rate</div>
                        </div>
                        <div class="metric-card">
                            <div class="metric-value">{len(data.get('error_distribution', {}))}</div>
                            <div class="metric-label">Unique Error Codes</div>
                        </div>
                    </div>
                    
                    <h2>⚠️ Error Distribution</h2>
                    <div class="table-container">
                        <table>
                            <tr>
                                <th>Error Code</th>
                                <th>Count</th>
                                <th>Percentage</th>
                            </tr>
        """
        
        # Add error distribution rows
        total_errors = data.get('total_errors', 1)
        if 'error_distribution' in data:
            for code, count in data['error_distribution'].items():
                percentage = (count / total_errors * 100) if total_errors > 0 else 0
                html_content += f"""
                            <tr>
                                <td>{code}</td>
                                <td>{count}</td>
                                <td>{percentage:.1f}%</td>
                            </tr>
                """
        
        html_content += f"""
                        </table>
                    </div>
                    
                    <h2>🎯 Top Error Sources</h2>
                    <div class="table-container">
                        <table>
                            <tr>
                                <th>IP Address</th>
                                <th>Error Count</th>
                                <th>Risk Level</th>
                            </tr>
        """
        
        # Add top IPs rows
        if 'top_error_ips' in data:
            for ip, count in data['top_error_ips'][:10]:
                risk_level = "🔴 High" if count > 500 else "🟡 Medium" if count > 100 else "🟢 Low"
                html_content += f"""
                            <tr>
                                <td>{ip}</td>
                                <td>{count}</td>
                                <td>{risk_level}</td>
                            </tr>
                """
        
        # Add anomalies section if exists
        if 'anomalies' in data:
            html_content += f"""
                    <h2>🚨 Anomaly Detection Results</h2>
                    <div class="anomaly-badge">
                        Detected {data['anomalies'].get('count', 0)} anomalies
                    </div>
                    <p>Anomaly Rate: {data['anomalies'].get('percentage', 0):.2f}%</p>
            """
        
        html_content += f"""
                </div>
                
                <div class="footer">
                    <p>Report generated by Advanced Log Analyzer • {self.timestamp}</p>
                    <p>Visualizations saved in 'visualizations' folder</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        filename = f"reports/log_analysis_{self.timestamp}.html"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return filename
    
    def _generate_json_report(self, data: Dict) -> str:
        """Generate JSON report"""
        filename = f"reports/log_analysis_{self.timestamp}.json"
        
        # Convert Counter objects to dict
        report_data = {}
        for key, value in data.items():
            if hasattr(value, 'most_common'):
                report_data[key] = dict(value.most_common())
            elif isinstance(value, set):
                report_data[key] = list(value)
            else:
                report_data[key] = value
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        return filename
    
    def _generate_markdown_report(self, data: Dict) -> str:
        """Generate markdown report for GitHub/GitLab"""
        filename = f"reports/log_analysis_{self.timestamp}.md"
        
        md_content = f"""# Log Analysis Report

## Executive Summary

- **Total Requests**: {data.get('total_requests', 0):,}
- **Total Errors**: {data.get('total_errors', 0):,}
- **Error Rate**: {data.get('error_rate', 0):.2f}%
- **Unique Error Codes**: {len(data.get('error_distribution', {}))}

## Error Distribution

| Error Code | Count | Percentage |
|------------|-------|------------|
"""
        
        total_errors = data.get('total_errors', 1)
        if 'error_distribution' in data:
            for code, count in data['error_distribution'].items():
                percentage = (count / total_errors * 100) if total_errors > 0 else 0
                md_content += f"| {code} | {count} | {percentage:.1f}% |\n"
        
        md_content += """
## Top 10 Error Generating IPs

| IP Address | Error Count | Risk Level |
|------------|-------------|------------|
"""
        
        if 'top_error_ips' in data:
            for ip, count in data['top_error_ips'][:10]:
                risk = "🔴 High" if count > 500 else "🟡 Medium" if count > 100 else "🟢 Low"
                md_content += f"| {ip} | {count} | {risk} |\n"
        
        if 'anomalies' in data:
            md_content += f"""
## Anomaly Detection

Detected **{data['anomalies'].get('count', 0)}** anomalies ({data['anomalies'].get('percentage', 0):.2f}%)
"""
        
        md_content += f"""
---

*Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
*Visualizations saved in the 'visualizations' folder*
"""
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        return filename
    
    def _generate_text_report(self, data: Dict) -> str:
        """Generate simple text report"""
        filename = f"reports/log_analysis_{self.timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("LOG ANALYSIS REPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            
            f.write("SUMMARY STATISTICS:\n")
            f.write("-" * 40 + "\n")
            f.write(f"Total Requests: {data.get('total_requests', 0):,}\n")
            f.write(f"Total Errors: {data.get('total_errors', 0):,}\n")
            f.write(f"Error Rate: {data.get('error_rate', 0):.2f}%\n\n")
            
            f.write("TOP ERROR CODES:\n")
            f.write("-" * 40 + "\n")
            if 'error_distribution' in data:
                for code, count in data['error_distribution'].most_common(10):
                    f.write(f"{code}: {count} errors\n")
            
            f.write("\nTOP ERROR SOURCES:\n")
            f.write("-" * 40 + "\n")
            if 'top_error_ips' in data:
                for ip, count in data['top_error_ips'][:10]:
                    f.write(f"{ip}: {count} errors\n")
        
        return filename

# Test function
if __name__ == "__main__":
    generator = MultiFormatReportGenerator()
    
    sample_data = {
        'total_requests': 12500,
        'total_errors': 342,
        'error_rate': 2.74,
        'error_distribution': {'404': 120, '500': 85, '403': 67, '400': 45},
        'top_error_ips': [('192.168.1.100', 89), ('10.0.0.50', 67)]
    }
    
    print("Testing report generation...")
    html_report = generator.generate_report(sample_data, 'html')
    print(f"HTML report created: {html_report}")
    
    json_report = generator.generate_report(sample_data, 'json')
    print(f"JSON report created: {json_report}")
    
    md_report = generator.generate_report(sample_data, 'markdown')
    print(f"Markdown report created: {md_report}")