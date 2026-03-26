import json
from typing import List, Dict, Any

class ConsoleFormatter:
    def format(self, results: List[Dict[str, Any]]):
        """生成控制台格式的报告
        
        Args:
            results: 测试结果列表
        """
        print("\n===== API Test Report =====")
        print(f"Total tests: {len(results)}")
        print(f"Successful: {sum(1 for r in results if r['success'])}")
        print(f"Failed: {sum(1 for r in results if not r['success'])}")
        print(f"Average response time: {sum(r['response_time'] for r in results) / len(results):.2f}ms")
        print("\nDetails:")
        
        for i, result in enumerate(results, 1):
            print(f"\nTest {i}:")
            print(f"  Name: {result.get('test_name', 'N/A')}")
            print(f"  Method: {result['method']}")
            print(f"  URL: {result['url']}")
            print(f"  Status: {'PASS' if result['success'] else 'FAIL'}")
            print(f"  Status Code: {result['status_code']}")
            print(f"  Response Time: {result['response_time']}ms")
            print(f"  Attempts: {result.get('attempt', 0) + 1}")
            
            if not result['success'] and 'error' in result:
                print(f"  Error: {result['error']}")
            
            if 'response_json' in result:
                print(f"  Response JSON: {json.dumps(result['response_json'], indent=2)}")
            elif 'response_text' in result:
                print(f"  Response Text: {result['response_text']}")
