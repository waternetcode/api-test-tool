import csv
from datetime import datetime
from typing import List, Dict, Any

class CSVFormatter:
    def format(self, results: List[Dict[str, Any]]):
        """生成CSV格式的报告
        
        Args:
            results: 测试结果列表
        """
        report_file = f"api_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        with open(report_file, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['timestamp', 'test_name', 'method', 'url', 'status_code', 'response_time', 'success', 'error', 'attempt']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for result in results:
                row = {
                    'timestamp': result.get('timestamp'),
                    'test_name': result.get('test_name', ''),
                    'method': result.get('method'),
                    'url': result.get('url'),
                    'status_code': result.get('status_code'),
                    'response_time': result.get('response_time'),
                    'success': result.get('success'),
                    'error': result.get('error', ''),
                    'attempt': result.get('attempt', 0)
                }
                writer.writerow(row)
        print(f"CSV report generated: {report_file}")
