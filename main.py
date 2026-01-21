import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path
import json

from src.log_parser import AdvancedLogParser
from src.analyzer import SmartLogAnalyzer
from src.anomaly_detector import AnomalyDetector
from src.visualizer import InteractiveVisualizer
from src.report_generator import MultiFormatReportGenerator
from src.optimizer import PerformanceMonitor

def setup_logging():
    """Setup comprehensive logging"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"log_analysis_{timestamp}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return logging.getLogger(__name__)

def main():
    """Main application entry point"""
    parser = argparse.ArgumentParser(description="Advanced Log File Analyzer")
    parser.add_argument("log_file", help="Path to log file")
    parser.add_argument("--format", choices=['html', 'json', 'md', 'txt'], 
                       default='html', help="Report format")
    parser.add_argument("--visualize", action='store_true', 
                       help="Generate visualizations")
    parser.add_argument("--detect-anomalies", action='store_true',
                       help="Run anomaly detection")
    parser.add_argument("--theme", choices=['dark', 'light'], default='dark',
                       help="Visualization theme")
    parser.add_argument("--output-dir", default="reports",
                       help="Output directory for reports and visualizations")
    
    args = parser.parse_args()
    
    # Setup
    logger = setup_logging()
    logger.info(f"Starting log analysis of: {args.log_file}")
    
    try:
        # Initialize components
        parser_obj = AdvancedLogParser()
        analyzer = SmartLogAnalyzer()
        visualizer = InteractiveVisualizer(theme=args.theme)
        report_gen = MultiFormatReportGenerator()
        
        # Create output directories
        Path(args.output_dir).mkdir(exist_ok=True)
        Path("visualizations").mkdir(exist_ok=True)
        
        # Parse logs with timing
        logger.info("Parsing log file...")
        start_time = time.time()
        log_entries = list(parser_obj.parse_log_file(args.log_file))
        parse_time = time.time() - start_time
        
        if not log_entries:
            logger.error("No valid log entries found")
            return
        
        logger.info(f"Parsed {len(log_entries):,} log entries in {parse_time:.2f} seconds")
        
        # Analyze
        logger.info("Analyzing log data...")
        analysis_start = time.time()
        analysis_results = analyzer.analyze_streaming(log_entries)
        analysis_time = time.time() - analysis_start
        
        # Calculate additional metrics
        analysis_results['error_rate'] = analyzer.calculate_error_rate(analysis_results)
        analysis_results['top_error_ips'] = analyzer.get_top_n_ips(
            analysis_results['top_error_ips'], 
            n=10
        )
        
        # Generate summary statistics
        summary = analyzer.get_summary_statistics(analysis_results)
        analysis_results.update(summary)
        
        logger.info(f"Analysis completed in {analysis_time:.2f} seconds")
        
        # Anomaly Detection (Optional)
        if args.detect_anomalies and len(log_entries) > 0:
            logger.info("Running anomaly detection...")
            detector = AnomalyDetector()
            features = detector.extract_features(log_entries)
            
            if not features.empty:
                anomalies = detector.detect_anomalies(features)
                anomaly_report = detector.get_anomaly_report(log_entries, anomalies)
                
                analysis_results['anomalies'] = {
                    'count': int(anomalies.sum()),
                    'percentage': (anomalies.sum() / len(anomalies) * 100) if len(anomalies) > 0 else 0,
                    'sample_anomalies': anomaly_report.head(10).to_dict('records') if not anomaly_report.empty else []
                }
                logger.info(f"Detected {int(anomalies.sum()):,} anomalies")
        
        # Visualizations (Optional)
        if args.visualize:
            logger.info("Generating visualizations...")
            viz_start = time.time()
            
            # Create comprehensive report
            visualizer.create_comprehensive_report(
                analysis_results,
                save_dir="visualizations"
            )
            
            # Create individual charts
            visualizer.create_error_distribution_chart(
                analysis_results,
                save_path="visualizations"
            )
            
            viz_time = time.time() - viz_start
            logger.info(f"Visualizations generated in {viz_time:.2f} seconds")
            logger.info(f"Visualizations saved to 'visualizations/' folder")
        
        # Generate Report
        logger.info(f"Generating {args.format.upper()} report...")
        report_start = time.time()
        report_path = report_gen.generate_report(analysis_results, args.format)
        report_time = time.time() - report_start
        
        logger.info(f"Report generated in {report_time:.2f} seconds")
        logger.info(f"Analysis complete! Report saved to: {report_path}")
        
        # Print summary to console
        print("\n" + "="*60)
        print("🚀 LOG ANALYSIS COMPLETE")
        print("="*60)
        print(f"📊 Summary Statistics:")
        print(f"   • Total Requests: {analysis_results['total_requests']:,}")
        print(f"   • Total Errors: {analysis_results['total_errors']:,}")
        print(f"   • Error Rate: {analysis_results['error_rate']:.2f}%")
        print(f"   • Unique Error Codes: {analysis_results['unique_error_codes']}")
        
        print(f"\n🎯 Top 5 Error IPs:")
        for ip, count in analysis_results['top_error_ips'][:5]:
            print(f"   • {ip}: {count:,} errors")
        
        if args.detect_anomalies and 'anomalies' in analysis_results:
            print(f"\n🚨 Anomalies Detected: {analysis_results['anomalies']['count']:,}")
            print(f"   Anomaly Rate: {analysis_results['anomalies']['percentage']:.2f}%")
        
        print(f"\n📁 Output Files:")
        print(f"   • Report: {report_path}")
        if args.visualize:
            print(f"   • Visualizations: visualizations/ folder")
        
        print(f"\n⏱️ Performance:")
        print(f"   • Parsing Time: {parse_time:.2f}s")
        print(f"   • Analysis Time: {analysis_time:.2f}s")
        print(f"   • Total Time: {parse_time + analysis_time:.2f}s")
        print("="*60)
        
    except FileNotFoundError:
        logger.error(f"Log file not found: {args.log_file}")
        print(f"\n❌ ERROR: Log file not found: {args.log_file}")
        print("Please check the file path and try again.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}", exc_info=True)
        print(f"\n❌ ERROR: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    import time
    main()