import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from datetime import datetime
import os
from matplotlib.patches import Patch
from typing import Dict, List, Tuple

class InteractiveVisualizer:
    """
    Creates beautiful visualizations using Matplotlib/Seaborn
    No Plotly dependency
    """
    
    def __init__(self, theme='dark'):
        self.theme = theme
        self.set_theme()
        
    def set_theme(self):
        """Set visualization theme"""
        if self.theme == 'dark':
            plt.style.use('dark_background')
            self.colors = ['#FF6B6B', '#4ECDC4', '#FFD166', '#06D6A0', '#118AB2']
            self.bg_color = '#0f172a'
            self.text_color = '#e2e8f0'
            self.grid_color = '#1e293b'
        else:
            plt.style.use('seaborn-v0_8-whitegrid')
            self.colors = plt.cm.Set3(np.linspace(0, 1, 12))
            self.bg_color = '#ffffff'
            self.text_color = '#334155'
            self.grid_color = '#e2e8f0'
        
        # Set global style
        plt.rcParams['figure.facecolor'] = self.bg_color
        plt.rcParams['axes.facecolor'] = self.bg_color
        plt.rcParams['text.color'] = self.text_color
        plt.rcParams['axes.labelcolor'] = self.text_color
        plt.rcParams['xtick.color'] = self.text_color
        plt.rcParams['ytick.color'] = self.text_color
        plt.rcParams['grid.color'] = self.grid_color
    
    def create_error_distribution_chart(self, error_data: Dict, save_path: str = None):
        """Create error distribution chart"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Error Analysis Dashboard', fontsize=16, fontweight='bold', color=self.text_color)
        
        # 1. Error Code Distribution (Pie chart)
        if 'error_distribution' in error_data and error_data['error_distribution']:
            error_codes = list(error_data['error_distribution'].keys())
            error_counts = list(error_data['error_distribution'].values())
            
            wedges, texts, autotexts = axes[0, 0].pie(
                error_counts, 
                labels=error_codes, 
                autopct='%1.1f%%',
                colors=self.colors[:len(error_codes)],
                startangle=90
            )
            axes[0, 0].set_title('Error Code Distribution', fontsize=14, fontweight='bold')
            axes[0, 0].axis('equal')
        
        # 2. Top Error IPs (Bar chart)
        if 'top_error_ips' in error_data and error_data['top_error_ips']:
            top_ips = error_data['top_error_ips'][:8]
            ip_addresses = [ip[0] for ip in top_ips]
            ip_counts = [ip[1] for ip in top_ips]
            
            bars = axes[0, 1].barh(ip_addresses, ip_counts, color=self.colors[0])
            axes[0, 1].set_title('Top Error Generating IPs', fontsize=14, fontweight='bold')
            axes[0, 1].set_xlabel('Error Count')
            
            # Add value labels
            for bar in bars:
                width = bar.get_width()
                axes[0, 1].text(width, bar.get_y() + bar.get_height()/2, 
                              f' {int(width)}', va='center', fontweight='bold')
        
        # 3. Request Methods Distribution (Bar chart)
        if 'method_distribution' in error_data and error_data['method_distribution']:
            methods = list(error_data['method_distribution'].keys())
            method_counts = list(error_data['method_distribution'].values())
            
            axes[1, 0].bar(methods, method_counts, color=self.colors[1:len(methods)+1])
            axes[1, 0].set_title('Request Methods Distribution', fontsize=14, fontweight='bold')
            axes[1, 0].set_ylabel('Count')
            axes[1, 0].tick_params(axis='x', rotation=45)
        
        # 4. Summary Metrics (Text/Table)
        axes[1, 1].axis('off')
        if 'total_requests' in error_data and 'total_errors' in error_data:
            summary_text = f"""
            📊 Summary Statistics
            
            Total Requests: {error_data.get('total_requests', 0):,}
            Total Errors: {error_data.get('total_errors', 0):,}
            Error Rate: {error_data.get('error_rate', 0):.2f}%
            
            Unique Error Codes: {len(error_data.get('error_distribution', {}))}
            Unique IPs with Errors: {len(error_data.get('top_error_ips', {}))}
            """
            
            axes[1, 1].text(0.1, 0.5, summary_text, fontsize=12, 
                           verticalalignment='center', fontfamily='monospace')
        
        plt.tight_layout()
        
        if save_path:
            os.makedirs(save_path, exist_ok=True)
            plt.savefig(f"{save_path}/error_dashboard.png", dpi=300, bbox_inches='tight')
            plt.savefig(f"{save_path}/error_dashboard.pdf", bbox_inches='tight')
        
        return fig
    
    def create_hourly_heatmap(self, hourly_data: Dict, save_path: str = None):
        """Create hourly traffic heatmap"""
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Create heatmap data
        hours = list(range(24))
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        
        # Create sample data if not provided
        if not hourly_data:
            heatmap_data = np.random.randint(0, 100, size=(7, 24))
        else:
            # Convert hourly_data dict to matrix
            heatmap_data = np.zeros((7, 24))
            # You would need to implement actual data conversion here
        
        im = ax.imshow(heatmap_data, cmap='YlOrRd', aspect='auto')
        
        ax.set_xticks(np.arange(24))
        ax.set_yticks(np.arange(7))
        ax.set_xticklabels([f'{h:02d}:00' for h in hours])
        ax.set_yticklabels(days)
        ax.set_title('Hourly Traffic Pattern', fontsize=14, fontweight='bold')
        ax.set_xlabel('Hour of Day')
        ax.set_ylabel('Day of Week')
        
        # Add colorbar
        cbar = ax.figure.colorbar(im, ax=ax)
        cbar.ax.set_ylabel('Request Count', rotation=-90, va="bottom")
        
        plt.tight_layout()
        
        if save_path:
            os.makedirs(save_path, exist_ok=True)
            plt.savefig(f"{save_path}/hourly_heatmap.png", dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_anomaly_timeline(self, log_entries: List[Dict], anomalies: np.ndarray, save_path: str = None):
        """Create anomaly detection timeline"""
        if len(log_entries) == 0 or len(anomalies) == 0:
            return None
        
        fig, ax = plt.subplots(figsize=(14, 6))
        
        # Extract timestamps and status codes
        timestamps = []
        status_codes = []
        
        for i, entry in enumerate(log_entries[:500]):  # Limit to 500 points for clarity
            if i < len(anomalies):
                timestamps.append(i)  # Using index as x-axis
                status_codes.append(int(entry.get('status', 200)))
        
        # Plot normal points
        normal_mask = anomalies[:len(timestamps)] == 0
        anomaly_mask = anomalies[:len(timestamps)] == 1
        
        ax.scatter(np.array(timestamps)[normal_mask], 
                  np.array(status_codes)[normal_mask], 
                  c='green', alpha=0.6, s=20, label='Normal')
        
        # Plot anomalies
        ax.scatter(np.array(timestamps)[anomaly_mask], 
                  np.array(status_codes)[anomaly_mask], 
                  c='red', alpha=0.8, s=50, label='Anomaly', marker='X')
        
        ax.set_title('Anomaly Detection Timeline', fontsize=14, fontweight='bold')
        ax.set_xlabel('Log Entry Index')
        ax.set_ylabel('Status Code')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            os.makedirs(save_path, exist_ok=True)
            plt.savefig(f"{save_path}/anomaly_timeline.png", dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_comprehensive_report(self, analysis_data: Dict, save_dir: str = "reports"):
        """Create a comprehensive visual report with multiple charts"""
        os.makedirs(save_dir, exist_ok=True)
        
        figures = []
        
        # 1. Main dashboard
        fig1 = self.create_error_distribution_chart(analysis_data, save_dir)
        figures.append(fig1)
        
        # 2. Hourly heatmap
        fig2 = self.create_hourly_heatmap(analysis_data.get('hourly_traffic', {}), save_dir)
        figures.append(fig2)
        
        # 3. If anomalies exist, create timeline
        if 'anomalies' in analysis_data and analysis_data['anomalies'].get('count', 0) > 0:
            # This would require the original log entries
            pass
        
        # 4. Create KPI summary figure
        fig3, ax = plt.subplots(figsize=(10, 4))
        ax.axis('off')
        
        kpi_text = f"""
        🚀 LOG ANALYSIS REPORT
        
        📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        📊 Key Performance Indicators:
        
        • Total Requests: {analysis_data.get('total_requests', 0):,}
        • Total Errors: {analysis_data.get('total_errors', 0):,}
        • Error Rate: {analysis_data.get('error_rate', 0):.2f}%
        • Unique Error Sources: {len(analysis_data.get('error_distribution', {}))}
        
        🎯 Top Error IPs:
        """
        
        if 'top_error_ips' in analysis_data:
            for i, (ip, count) in enumerate(analysis_data['top_error_ips'][:3], 1):
                kpi_text += f"\n{i}. {ip}: {count:,} errors"
        
        ax.text(0.1, 0.5, kpi_text, fontsize=11, fontfamily='monospace',
                verticalalignment='center')
        
        plt.tight_layout()
        plt.savefig(f"{save_dir}/kpi_summary.png", dpi=300, bbox_inches='tight')
        figures.append(fig3)
        
        return figures

# Test function
if __name__ == "__main__":
    # Test the visualizer
    visualizer = InteractiveVisualizer(theme='dark')
    
    # Create sample data
    sample_data = {
        'total_requests': 12500,
        'total_errors': 342,
        'error_rate': 2.74,
        'error_distribution': {'404': 120, '500': 85, '403': 67, '400': 45},
        'top_error_ips': [('192.168.1.100', 89), ('10.0.0.50', 67), ('172.16.0.10', 45)],
        'method_distribution': {'GET': 8500, 'POST': 3000, 'PUT': 800, 'DELETE': 200}
    }
    
    print("Creating visualizations...")
    fig = visualizer.create_error_distribution_chart(sample_data, "test_output")
    print("Visualizations created successfully! Check 'test_output' folder.")
    plt.show()