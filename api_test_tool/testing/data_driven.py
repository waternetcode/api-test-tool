from typing import List, Dict, Any

class DataDrivenTest:
    def __init__(self, data_set: List[Dict[str, Any]]):
        self.data_set = data_set
    
    def run(self, test_func, **kwargs):
        """运行数据驱动测试
        
        Args:
            test_func: 测试函数
            **kwargs: 其他参数
            
        Returns:
            测试结果列表
        """
        results = []
        for i, data in enumerate(self.data_set):
            print(f"Running test with data set {i+1}: {data}")
            result = test_func(data, **kwargs)
            results.append(result)
        return results
    
    def add_data(self, data: Dict[str, Any]):
        """添加数据
        
        Args:
            data: 测试数据
        """
        self.data_set.append(data)
    
    def clear_data(self):
        """清除所有数据"""
        self.data_set.clear()
    
    def get_data_count(self) -> int:
        """获取数据数量
        
        Returns:
            数据数量
        """
        return len(self.data_set)
