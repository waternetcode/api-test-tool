import json
import concurrent.futures
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

class TestSuiteManager:
    def __init__(self):
        self.test_suites = {}
    
    def add_test_case(self, suite_name: str, test_name: str, method: str, endpoint: str, **kwargs):
        """添加测试用例
        
        Args:
            suite_name: 测试套件名称
            test_name: 测试用例名称
            method: HTTP方法
            endpoint: API端点
            **kwargs: 其他请求参数
        """
        if suite_name not in self.test_suites:
            self.test_suites[suite_name] = {}
        
        self.test_suites[suite_name][test_name] = {
            "method": method,
            "endpoint": endpoint,
            **kwargs
        }
        logger.info(f"Added test case: {suite_name}.{test_name}")
    
    def add_data_driven_test(self, suite_name: str, test_name: str, method: str, endpoint: str, data_set: List[Dict[str, Any]], **kwargs):
        """添加数据驱动测试
        
        Args:
            suite_name: 测试套件名称
            test_name: 测试用例名称
            method: HTTP方法
            endpoint: API端点
            data_set: 数据集
            **kwargs: 其他请求参数
        """
        if suite_name not in self.test_suites:
            self.test_suites[suite_name] = {}
        
        self.test_suites[suite_name][test_name] = {
            "method": method,
            "endpoint": endpoint,
            "data_set": data_set,
            **kwargs
        }
        logger.info(f"Added data-driven test: {suite_name}.{test_name}")
    
    def run_test_suite(self, suite_name: str, request_handler, concurrency: int = 1, variable_manager=None) -> List[Dict[str, Any]]:
        """运行测试套件
        
        Args:
            suite_name: 测试套件名称
            request_handler: 请求处理器
            concurrency: 并发数
            variable_manager: 变量管理器
            
        Returns:
            测试结果列表
        """
        if suite_name not in self.test_suites:
            logger.error(f"Test suite '{suite_name}' not found")
            return []
        
        test_cases = self.test_suites[suite_name]
        results = []
        
        def run_test(test_name, test_data):
            method = test_data["method"]
            endpoint = test_data["endpoint"]
            
            # 处理数据驱动测试
            if "data_set" in test_data:
                data_results = []
                for i, data in enumerate(test_data["data_set"]):
                    # 临时设置变量
                    if variable_manager:
                        for key, value in data.items():
                            variable_manager.set_variable(f"data_{key}", value)
                    
                    # 渲染模板
                    if variable_manager:
                        from api_test_tool.core.template import TemplateRenderer
                        renderer = TemplateRenderer()
                        rendered_endpoint = renderer.render(endpoint, variable_manager.get_all_variables())
                        test_kwargs = {k: v for k, v in test_data.items() if k not in ["method", "endpoint", "data_set"]}
                        
                        # 渲染kwargs中的模板
                        if 'json' in test_kwargs:
                            test_kwargs['json'] = renderer.render_dict(test_kwargs['json'], variable_manager.get_all_variables())
                        if 'data' in test_kwargs:
                            if isinstance(test_kwargs['data'], str):
                                test_kwargs['data'] = renderer.render(test_kwargs['data'], variable_manager.get_all_variables())
                    else:
                        rendered_endpoint = endpoint
                        test_kwargs = {k: v for k, v in test_data.items() if k not in ["method", "endpoint", "data_set"]}
                    
                    logger.info(f"Running data-driven test: {test_name}[{i+1}] - {method} {rendered_endpoint}")
                    result = request_handler.request(method, rendered_endpoint, **test_kwargs)
                    result["test_name"] = f"{test_name}[{i+1}]"
                    data_results.append(result)
                return data_results
            else:
                test_kwargs = {k: v for k, v in test_data.items() if k not in ["method", "endpoint"]}
                
                # 渲染模板
                if variable_manager:
                    from api_test_tool.core.template import TemplateRenderer
                    renderer = TemplateRenderer()
                    rendered_endpoint = renderer.render(endpoint, variable_manager.get_all_variables())
                    
                    # 渲染kwargs中的模板
                    if 'json' in test_kwargs:
                        test_kwargs['json'] = renderer.render_dict(test_kwargs['json'], variable_manager.get_all_variables())
                    if 'data' in test_kwargs:
                        if isinstance(test_kwargs['data'], str):
                            test_kwargs['data'] = renderer.render(test_kwargs['data'], variable_manager.get_all_variables())
                else:
                    rendered_endpoint = endpoint
                
                logger.info(f"Running test: {test_name} - {method} {rendered_endpoint}")
                result = request_handler.request(method, rendered_endpoint, **test_kwargs)
                result["test_name"] = test_name
                return [result]
        
        if concurrency > 1:
            with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as executor:
                future_to_test = {}
                for test_name, test_data in test_cases.items():
                    future = executor.submit(run_test, test_name, test_data)
                    future_to_test[future] = test_name
                
                for future in concurrent.futures.as_completed(future_to_test):
                    test_name = future_to_test[future]
                    try:
                        test_results = future.result()
                        results.extend(test_results)
                    except Exception as e:
                        logger.error(f"Test {test_name} failed with exception: {str(e)}")
        else:
            for test_name, test_data in test_cases.items():
                test_results = run_test(test_name, test_data)
                results.extend(test_results)
        
        return results
    
    def run_all_test_suites(self, request_handler, concurrency: int = 1, variable_manager=None) -> List[Dict[str, Any]]:
        """运行所有测试套件
        
        Args:
            request_handler: 请求处理器
            concurrency: 并发数
            variable_manager: 变量管理器
            
        Returns:
            测试结果列表
        """
        all_results = []
        for suite_name in self.test_suites:
            logger.info(f"Running test suite: {suite_name}")
            suite_results = self.run_test_suite(suite_name, request_handler, concurrency, variable_manager)
            all_results.extend(suite_results)
        return all_results
    
    def save_test_suites(self, filename: str):
        """保存测试套件到文件
        
        Args:
            filename: 文件名
        """
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.test_suites, f, ensure_ascii=False, indent=2)
        logger.info(f"Test suites saved to: {filename}")
    
    def load_test_suites(self, filename: str):
        """从文件加载测试套件
        
        Args:
            filename: 文件名
        """
        with open(filename, 'r', encoding='utf-8') as f:
            self.test_suites = json.load(f)
        logger.info(f"Test suites loaded from: {filename}")
    
    def list_test_suites(self) -> List[str]:
        """列出所有测试套件
        
        Returns:
            测试套件名称列表
        """
        return list(self.test_suites.keys())
    
    def list_test_cases(self, suite_name: str) -> List[str]:
        """列出测试套件中的所有测试用例
        
        Args:
            suite_name: 测试套件名称
            
        Returns:
            测试用例名称列表
        """
        if suite_name in self.test_suites:
            return list(self.test_suites[suite_name].keys())
        return []
