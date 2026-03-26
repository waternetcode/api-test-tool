import argparse
from api_test_tool.core import RequestHandler, AuthManager, EnvironmentManager, VariableManager
from api_test_tool.testing import TestSuiteManager, AssertionManager
from api_test_tool.reports import ReportGenerator
from api_test_tool.performance import PerformanceTester

class CLI:
    def __init__(self):
        self.parser = argparse.ArgumentParser(description='API Test Tool')
        self._setup_arguments()
    
    def _setup_arguments(self):
        """设置命令行参数"""
        self.parser.add_argument('--base-url', help='API基础URL')
        self.parser.add_argument('--timeout', type=int, default=30, help='请求超时时间(秒)')
        self.parser.add_argument('--retries', type=int, default=0, help='失败重试次数')
        self.parser.add_argument('--retry-delay', type=float, default=1, help='重试延迟时间(秒)')
        self.parser.add_argument('--test-file', help='测试套件JSON文件')
        self.parser.add_argument('--concurrency', type=int, default=1, help='并发请求数')
        self.parser.add_argument('--format', choices=['console', 'json', 'csv'], default='console', help='报告格式')
        self.parser.add_argument('--performance', action='store_true', help='运行性能测试')
        self.parser.add_argument('--performance-iterations', type=int, default=10, help='性能测试迭代次数')
        self.parser.add_argument('--performance-concurrency', type=int, default=1, help='性能测试并发数')
        self.parser.add_argument('--endpoint', help='API端点')
        self.parser.add_argument('--method', default='GET', choices=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'], help='HTTP方法')
    
    def run(self):
        """运行命令行接口"""
        args = self.parser.parse_args()
        
        # 初始化组件
        request_handler = RequestHandler(
            timeout=args.timeout,
            retries=args.retries,
            retry_delay=args.retry_delay
        )
        
        # 设置基础URL
        if args.base_url:
            # 这里需要在RequestHandler中添加base_url参数的支持
            # 暂时我们通过环境变量来设置
            import os
            os.environ['API_BASE_URL'] = args.base_url
        
        variable_manager = VariableManager()
        test_suite_manager = TestSuiteManager()
        report_generator = ReportGenerator()
        
        # 处理测试文件
        if args.test_file:
            test_suite_manager.load_test_suites(args.test_file)
            results = test_suite_manager.run_all_test_suites(
                request_handler, 
                concurrency=args.concurrency,
                variable_manager=variable_manager
            )
            report_generator.generate_report(results, format=args.format)
        
        # 处理性能测试
        elif args.performance and args.endpoint:
            performance_tester = PerformanceTester(request_handler)
            results = performance_tester.run(
                args.method, 
                args.endpoint,
                iterations=args.performance_iterations,
                concurrency=args.performance_concurrency
            )
        
        # 运行示例
        else:
            self._run_example()
    
    def _run_example(self):
        """运行示例"""
        print("===== API Test Tool Example =====")
        
        # 初始化组件
        request_handler = RequestHandler(base_url="https://jsonplaceholder.typicode.com", retries=2, retry_delay=1)
        test_suite_manager = TestSuiteManager()
        report_generator = ReportGenerator()
        
        # 添加测试用例
        test_suite_manager.add_test_case("UserPosts", "GetPost1", "GET", "/posts/1")
        test_suite_manager.add_test_case("UserPosts", "CreatePost", "POST", "/posts", json={"title": "Test", "body": "Test", "userId": 1})
        test_suite_manager.add_test_case("UserPosts", "UpdatePost", "PUT", "/posts/1", json={"id": 1, "title": "Updated", "body": "Updated", "userId": 1})
        test_suite_manager.add_test_case("UserPosts", "DeletePost", "DELETE", "/posts/1")
        
        # 运行测试套件
        print("\nRunning test suite...")
        results = test_suite_manager.run_test_suite("UserPosts", request_handler, concurrency=2)
        
        # 生成报告
        print("\nGenerating reports...")
        report_generator.generate_report(results, format="console")
