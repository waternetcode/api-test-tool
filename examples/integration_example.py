#!/usr/bin/env python3
"""API Test Tool Integration Example"""

from api_test_tool import (
    RequestHandler, TestSuiteManager, ReportGenerator, 
    ConfigManager, DatabaseManager, MockServer
)

if __name__ == "__main__":
    print("===== API Test Tool Integration Example =====")
    
    # 1. 配置管理
    print("\n1. Config Management")
    config = ConfigManager()
    config.load_config("config.yaml")
    base_url = config.get("api.base_url", "https://jsonplaceholder.typicode.com")
    print(f"Base URL from config: {base_url}")
    
    # 2. Mock服务
    print("\n2. Mock Server")
    mock_server = MockServer(port=8080)
    
    # 添加Mock响应
    mock_server.add_response("/api/users/1", "GET", 200, {
        "id": 1,
        "name": "John Doe",
        "email": "john@example.com"
    })
    
    mock_server.add_response("/api/users", "POST", 201, {
        "id": 2,
        "name": "Jane Doe",
        "email": "jane@example.com"
    })
    
    # 启动Mock服务
    mock_server.start()
    mock_url = mock_server.get_url()
    print(f"Mock server running at: {mock_url}")
    
    # 3. 数据库集成（可选）
    print("\n3. Database Integration")
    db = DatabaseManager()
    # 连接SQLite数据库
    db.connect('sqlite', database='test.db')
    
    # 创建测试表
    db.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT)')
    db.execute('INSERT OR IGNORE INTO users (id, name, email) VALUES (?, ?, ?)', (1, 'John Doe', 'john@example.com'))
    
    # 查询数据
    user = db.fetch_one('SELECT * FROM users WHERE id = ?', (1,))
    print(f"User from database: {user}")
    
    # 4. API测试
    print("\n4. API Testing")
    
    # 测试真实API
    request_handler = RequestHandler(base_url=base_url)
    test_suite = TestSuiteManager()
    report_generator = ReportGenerator()
    
    # 添加测试用例
    test_suite.add_test_case("RealAPI", "GetPost", "GET", "/posts/1")
    test_suite.add_test_case("RealAPI", "CreatePost", "POST", "/posts", json={
        "title": "Test",
        "body": "Test Body",
        "userId": 1
    })
    
    # 运行测试
    results = test_suite.run_test_suite("RealAPI", request_handler)
    
    # 测试Mock API
    mock_request_handler = RequestHandler(base_url=mock_url)
    test_suite.add_test_case("MockAPI", "GetUser", "GET", "/api/users/1")
    test_suite.add_test_case("MockAPI", "CreateUser", "POST", "/api/users", json={
        "name": "Jane Doe",
        "email": "jane@example.com"
    })
    
    # 运行Mock测试
    mock_results = test_suite.run_test_suite("MockAPI", mock_request_handler)
    
    # 生成报告
    print("\n5. Generating Reports")
    all_results = results + mock_results
    report_generator.generate_report(all_results, format="console")
    
    # 6. 清理
    print("\n6. Cleanup")
    mock_server.stop()
    db.close()
    print("Integration example completed!")
