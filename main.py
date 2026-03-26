#!/usr/bin/env python3
"""API Test Tool Main Entry Point"""

from api_test_tool import RequestHandler, TestSuiteManager, ReportGenerator, PerformanceTester

if __name__ == "__main__":
    print("===== API Test Tool =====")
    
    # 初始化组件
    request_handler = RequestHandler(
        base_url="https://jsonplaceholder.typicode.com",
        retries=2,
        retry_delay=1
    )
    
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
    
    # 运行性能测试
    print("\nRunning performance test...")
    performance_tester = PerformanceTester(request_handler)
    performance_results = performance_tester.run("GET", "/posts/1", iterations=5, concurrency=2)
