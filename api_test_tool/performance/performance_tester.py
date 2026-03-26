import concurrent.futures
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class PerformanceTester:
    def __init__(self, request_handler):
        self.request_handler = request_handler
    
    def run(self, method: str, endpoint: str, iterations: int = 10, concurrency: int = 1, **kwargs) -> List[Dict[str, Any]]:
        """运行性能测试
        
        Args:
            method: HTTP方法
            endpoint: API端点
            iterations: 迭代次数
            concurrency: 并发数
            **kwargs: 其他请求参数
            
        Returns:
            测试结果列表
        """
        results = []
        
        def run_test():
            result = self.request_handler.request(method, endpoint, **kwargs)
            return result
        
        if concurrency > 1:
            with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as executor:
                futures = [executor.submit(run_test) for _ in range(iterations)]
                for future in concurrent.futures.as_completed(futures):
                    try:
                        result = future.result()
                        results.append(result)
                    except Exception as e:
                        logger.error(f"Performance test failed: {str(e)}")
        else:
            for _ in range(iterations):
                result = run_test()
                results.append(result)
        
        # 计算性能指标
        self._calculate_metrics(results, iterations, concurrency)
        
        return results
    
    def _calculate_metrics(self, results: List[Dict[str, Any]], iterations: int, concurrency: int):
        """计算性能指标
        
        Args:
            results: 测试结果列表
            iterations: 迭代次数
            concurrency: 并发数
        """
        if results:
            response_times = [r['response_time'] for r in results]
            avg_time = sum(response_times) / len(response_times)
            min_time = min(response_times)
            max_time = max(response_times)
            success_rate = sum(1 for r in results if r['success']) / len(results) * 100
            
            print("\n===== Performance Test Report =====")
            print(f"Total iterations: {iterations}")
            print(f"Concurrency: {concurrency}")
            print(f"Average response time: {avg_time:.2f}ms")
            print(f"Minimum response time: {min_time:.2f}ms")
            print(f"Maximum response time: {max_time:.2f}ms")
            print(f"Success rate: {success_rate:.2f}%")
