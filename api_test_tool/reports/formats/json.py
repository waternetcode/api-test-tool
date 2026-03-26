import json
from datetime import datetime
from typing import List, Dict, Any

class JSONFormatter:
    def format(self, results: List[Dict[str, Any]]):
        """生成JSON格式的报告
        
        Args:
            results: 测试结果列表
        """
        report_file = f"api_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"JSON report generated: {report_file}")
