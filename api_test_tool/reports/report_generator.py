from typing import List, Dict, Any, Optional
from .formats.console import ConsoleFormatter
from .formats.json import JSONFormatter
from .formats.csv import CSVFormatter

class ReportGenerator:
    def __init__(self):
        self.formatters = {
            'console': ConsoleFormatter(),
            'json': JSONFormatter(),
            'csv': CSVFormatter()
        }
    
    def generate_report(self, results: List[Dict[str, Any]], format: str = 'console', 
                      suite_name: Optional[str] = None):
        """生成报告
        
        Args:
            results: 测试结果列表
            format: 报告格式
            suite_name: 测试套件名称
        """
        if not results:
            print("No test results to report.")
            return
        
        # 过滤特定套件的结果
        results_to_report = results
        if suite_name:
            results_to_report = [r for r in results if r.get("suite_name") == suite_name]
        
        if format in self.formatters:
            self.formatters[format].format(results_to_report)
        else:
            print(f"Unknown format: {format}")
    
    def add_formatter(self, name: str, formatter):
        """添加自定义格式化器
        
        Args:
            name: 格式化器名称
            formatter: 格式化器对象
        """
        self.formatters[name] = formatter
    
    def list_formatters(self) -> List[str]:
        """列出所有可用的格式化器
        
        Returns:
            格式化器名称列表
        """
        return list(self.formatters.keys())
