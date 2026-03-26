# API Test Tool

一个功能强大的Python API测试工具，支持多种测试场景和高级功能。

## 功能特性

- **完整的HTTP方法支持**：GET、POST、PUT、DELETE、PATCH等
- **模板渲染系统**：使用Jinja2模板引擎，支持在请求中使用变量
- **认证系统**：支持Basic、Bearer Token和API Key认证
- **环境管理**：可以创建和切换不同的测试环境
- **变量系统**：支持设置和使用变量
- **钩子系统**：支持请求前后的自定义钩子
- **高级断言系统**：支持多种断言类型
- **数据驱动测试**：支持使用数据集运行多个测试用例
- **并发测试**：支持多线程并发执行测试
- **性能测试**：可以进行性能测试并生成详细的性能报告
- **多种报告格式**：支持控制台、JSON和CSV格式的测试报告
- **命令行接口**：支持通过命令行参数配置工具
- **测试套件管理**：可以创建、保存和加载测试套件
- **配置管理**：支持YAML和JSON格式的配置文件
- **数据库集成**：支持SQLite、MySQL和PostgreSQL数据库
- **Mock服务器**：内置Mock服务器，用于模拟API响应
- **错误处理系统**：完善的异常处理机制
- **日志系统**：详细的日志记录，支持控制台和文件输出

## 安装说明

### 1. 克隆项目

```bash
git clone <repository-url>
cd api-test-tool
```

### 2. 创建虚拟环境

```bash
# Windows
python -m venv venv

# Linux/Mac
python3 -m venv venv
```

### 3. 激活虚拟环境

```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 4. 安装依赖

```bash
pip install requests jinja2
```

## 快速开始

### 基本使用

```python
from api_test_tool import APITestTool

# 初始化工具
api = APITestTool(base_url="https://jsonplaceholder.typicode.com")

# 发送GET请求
response = api.get("/posts/1")
print(f"Status code: {response['status_code']}")
print(f"Response: {response['response_json']}")

# 发送POST请求
post_data = {
    "title": "Test Title",
    "body": "Test Body",
    "userId": 1
}
response = api.post("/posts", json=post_data)
print(f"Status code: {response['status_code']}")

# 生成报告
api.generate_report(format="console")
```

### 命令行使用

```bash
# 运行示例
python api_test_tool.py

# 使用自定义配置
python api_test_tool.py --base-url https://api.example.com --concurrency 5 --format json

# 运行测试套件
python api_test_tool.py --test-file test_suites.json --concurrency 3
```

## 详细使用方法

### 1. 基础请求

```python
# GET请求
response = api.get("/posts")

# POST请求
response = api.post("/posts", json={"title": "Test"})

# PUT请求
response = api.put("/posts/1", json={"title": "Updated"})

# DELETE请求
response = api.delete("/posts/1")

# PATCH请求
response = api.patch("/posts/1", json={"title": "Patched"})
```

### 2. 认证

```python
# Basic认证
api.set_auth("basic", ("username", "password"))

# Bearer Token
api.set_auth("bearer", "your_token_here")

# API Key
api.set_auth("api_key", ("X-API-Key", "your_api_key"))
```

### 3. 环境管理

```python
# 添加环境
api.add_environment("staging", {
    "base_url": "https://staging-api.example.com",
    "auth": {
        "method": "bearer",
        "credentials": "staging_token"
    },
    "variables": {
        "api_version": "v2"
    }
})

# 切换环境
api.switch_environment("staging")
```

### 4. 变量和模板

```python
# 设置变量
api.set_variable("user_id", 123)
api.set_variable("api_version", "v1")

# 在请求中使用变量
response = api.get("/{{ api_version }}/users/{{ user_id }}")

# 在JSON数据中使用变量
response = api.post("/users", json={
    "id": "{{ user_id }}",
    "name": "Test User"
})
```

### 5. 测试套件

```python
# 添加测试用例
api.add_test_case("UserTests", "GetUser", "GET", "/users/1")
api.add_test_case("UserTests", "CreateUser", "POST", "/users", json={"name": "Test"})

# 运行测试套件
results = api.run_test_suite("UserTests", concurrency=2)

# 运行所有测试套件
all_results = api.run_all_test_suites(concurrency=3)

# 保存测试套件
api.save_test_suites("test_suites.json")

# 加载测试套件
api.load_test_suites("test_suites.json")
```

### 6. 数据驱动测试

```python
# 准备数据集
data_set = [
    {"id": 1, "name": "User 1"},
    {"id": 2, "name": "User 2"},
    {"id": 3, "name": "User 3"}
]

# 添加数据驱动测试
api.add_data_driven_test("UserTests", "GetUser", "GET", "/users/{{ data_id }}", data_set)

# 运行测试套件
api.run_test_suite("UserTests")
```

### 7. 断言系统

```python
# 基本验证
response = api.get("/users/1")
validation = api.validate_response(
    response,
    expected_status=200,
    expected_json={"id": 1, "name": "John Doe"},
    expected_headers={"Content-Type": "application/json"}
)
print(f"Validation: {validation}")

# 高级断言
assertion = api.assert_response(
    response,
    status_code=200,
    json={"id": 1},
    max_response_time=500,
    headers={"Content-Type": "application/json"},
    custom=lambda r: r['response_json']['age'] > 18
)
print(f"Assertion passed: {assertion['passed']}")
print(f"Errors: {assertion['errors']}")
```

### 8. 性能测试

```python
# 运行性能测试
results = api.performance_test(
    "GET", "/posts/1",
    iterations=100,
    concurrency=10
)

# 输出性能报告
# 工具会自动生成性能测试报告
```

### 9. 钩子系统

```python
# 添加前置钩子
def pre_hook(method, url, kwargs):
    print(f"Before request: {method} {url}")
    # 添加自定义头部
    kwargs['headers']['X-Request-ID'] = "12345"

api.add_pre_hook(pre_hook)

# 添加后置钩子
def post_hook(result):
    print(f"After request: {result['status_code']} {result['response_time']}ms")
    # 提取变量
    if 'response_json' in result:
        api.set_variable("last_user_id", result['response_json'].get('id'))

api.add_post_hook(post_hook)
```

## 命令行参数

| 参数 | 描述 | 默认值 |
|------|------|--------|
| `--base-url` | API基础URL | 环境变量API_BASE_URL或None |
| `--timeout` | 请求超时时间(秒) | 30 |
| `--retries` | 失败重试次数 | 0 |
| `--retry-delay` | 重试延迟时间(秒) | 1 |
| `--test-file` | 测试套件JSON文件 | None |
| `--concurrency` | 并发请求数 | 1 |
| `--format` | 报告格式(console/json/csv) | console |

## 示例

### 完整示例

```python
from api_test_tool import APITestTool

# 初始化工具
api = APITestTool()

# 添加环境
api.add_environment("production", {
    "base_url": "https://jsonplaceholder.typicode.com",
    "retries": 2,
    "retry_delay": 1
})

# 切换到生产环境
api.switch_environment("production")

# 设置变量
api.set_variable("post_id", 1)

# 添加测试用例
api.add_test_case("Posts", "GetPost", "GET", "/posts/{{ post_id }}")
api.add_test_case("Posts", "CreatePost", "POST", "/posts", json={
    "title": "Test Post",
    "body": "Test Body",
    "userId": 1
})

# 添加数据驱动测试
data_set = [
    {"id": 1},
    {"id": 2},
    {"id": 3}
]
api.add_data_driven_test("Users", "GetUser", "GET", "/users/{{ data_id }}", data_set)

# 运行测试套件
api.run_test_suite("Posts", concurrency=2)
api.run_test_suite("Users", concurrency=3)

# 运行性能测试
api.performance_test("GET", "/posts/1", iterations=50, concurrency=5)

# 生成报告
api.generate_report(format="console")
api.generate_report(format="json")
api.generate_report(format="csv")

# 保存测试套件
api.save_test_suites("test_suites.json")
```

### 测试套件JSON文件示例

```json
{
  "UserTests": {
    "GetUser": {
      "method": "GET",
      "endpoint": "/users/1"
    },
    "CreateUser": {
      "method": "POST",
      "endpoint": "/users",
      "json": {
        "name": "Test User",
        "email": "test@example.com"
      }
    }
  },
  "PostTests": {
    "GetPosts": {
      "method": "GET",
      "endpoint": "/posts"
    },
    "CreatePost": {
      "method": "POST",
      "endpoint": "/posts",
      "json": {
        "title": "Test Post",
        "body": "Test Body",
        "userId": 1
      }
    }
  }
}
```

## 项目结构

```
api_test_tool/
├── core/                # 核心功能模块
│   ├── request_handler.py  # HTTP请求处理
│   ├── auth.py             # 认证管理
│   ├── environment.py      # 环境管理
│   ├── variables.py        # 变量管理
│   ├── template.py         # 模板渲染
│   ├── config.py           # 配置管理
│   ├── database.py         # 数据库集成
│   ├── logger.py           # 日志系统
│   └── error_handling.py   # 错误处理
├── testing/             # 测试模块
│   ├── test_suite.py       # 测试套件管理
│   ├── assertions.py       # 断言系统
│   └── data_driven.py      # 数据驱动测试
├── reports/             # 报告模块
│   ├── report_generator.py # 报告生成器
│   └── formats/            # 报告格式
├── performance/         # 性能测试模块
│   └── performance_tester.py # 性能测试
├── hooks/               # 钩子系统
│   └── hook_manager.py     # 钩子管理
├── mock/                # Mock服务器
│   └── mock_server.py      # Mock服务器实现
├── cli/                 # 命令行接口
│   └── cli.py              # CLI实现
└── __init__.py         # 包初始化
```

## 高级功能

### 1. 自定义认证方法

你可以通过创建自定义认证类来添加自定义认证方法：

```python
from api_test_tool import RequestHandler

# 创建请求处理器
request_handler = RequestHandler(base_url="https://api.example.com")

# 自定义认证头部
def custom_auth_hook(method, url, kwargs):
    # 实现自定义认证逻辑
    headers = kwargs.get('headers', {})
    headers['X-Custom-Auth'] = 'custom_token'
    kwargs['headers'] = headers

# 添加认证钩子
request_handler.add_pre_hook(custom_auth_hook)

# 发送请求
response = request_handler.get("/api/resource")
```

### 2. 自定义报告格式

你可以通过扩展报告生成器来添加自定义报告格式：

```python
from api_test_tool import ReportGenerator

# 创建报告生成器
report_generator = ReportGenerator()

# 自定义报告格式
def generate_custom_report(results):
    # 实现自定义报告逻辑
    print("Custom report:")
    for result in results:
        print(f"{result['test_name']}: {result['status_code']} - {result['response_time']}ms")

# 生成自定义报告
generate_custom_report(results)
```

### 3. 集成测试框架

你可以将API测试工具与 pytest 等测试框架集成：

```python
import pytest
from api_test_tool import RequestHandler

class TestAPI:
    def setup_method(self):
        self.request_handler = RequestHandler(base_url="https://jsonplaceholder.typicode.com")
    
    def test_get_post(self):
        response = self.request_handler.get("/posts/1")
        assert response['status_code'] == 200
        assert 'id' in response['response_json']
    
    def test_create_post(self):
        data = {"title": "Test", "body": "Test", "userId": 1}
        response = self.request_handler.post("/posts", json=data)
        assert response['status_code'] == 201
        assert response['response_json']['title'] == "Test"
```

## 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开 Pull Request

## 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 联系方式

- 项目链接: <repository-url>
- 作者: <your-name>
