#!/usr/bin/env python3
import requests
import json
import time
import csv
import os
import concurrent.futures
import argparse
import logging
import jinja2
import hashlib
import hmac
import base64
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable, Union

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class APITestTool:
    def __init__(self, base_url=None, timeout=30, retries=0, retry_delay=1):
        self.base_url = base_url or os.environ.get('API_BASE_URL')
        self.timeout = timeout
        self.retries = retries
        self.retry_delay = retry_delay
        self.test_results = []
        self.test_suites = {}
        self.variables = {}
        self.environments = {}
        self.current_environment = None
        self.jinja_env = jinja2.Environment(loader=jinja2.BaseLoader())
        self.auth_method = None
        self.auth_credentials = None
        self.pre_hooks = []
        self.post_hooks = []
    
    def render_template(self, template_string):
        context = {**self.variables, **os.environ}
        template = self.jinja_env.from_string(template_string)
        return template.render(context)
    
    def apply_auth(self, kwargs):
        if not self.auth_method:
            return kwargs
        
        headers = kwargs.get('headers', {})
        
        if self.auth_method == 'basic':
            import base64
            username, password = self.auth_credentials
            auth_str = f"{username}:{password}"
            auth_bytes = auth_str.encode('utf-8')
            auth_base64 = base64.b64encode(auth_bytes).decode('utf-8')
            headers['Authorization'] = f"Basic {auth_base64}"
        
        elif self.auth_method == 'bearer':
            token = self.auth_credentials
            headers['Authorization'] = f"Bearer {token}"
        
        elif self.auth_method == 'api_key':
            key_name, key_value = self.auth_credentials
            headers[key_name] = key_value
        
        kwargs['headers'] = headers
        return kwargs
    
    def request(self, method, endpoint, **kwargs):
        # 渲染模板
        endpoint = self.render_template(endpoint)
        if 'json' in kwargs:
            kwargs['json'] = json.loads(self.render_template(json.dumps(kwargs['json'])))
        if 'data' in kwargs:
            kwargs['data'] = self.render_template(kwargs['data'])
        if 'headers' in kwargs:
            rendered_headers = {}
            for key, value in kwargs['headers'].items():
                rendered_headers[key] = self.render_template(str(value))
            kwargs['headers'] = rendered_headers
        
        # 应用认证
        kwargs = self.apply_auth(kwargs)
        
        url = f"{self.base_url}{endpoint}" if self.base_url else endpoint
        attempt = 0
        
        while attempt <= self.retries:
            start_time = time.time()
            
            # 执行前置钩子
            for hook in self.pre_hooks:
                hook(method, url, kwargs)
            
            try:
                response = requests.request(
                    method=method,
                    url=url,
                    timeout=self.timeout,
                    **kwargs
                )
                response_time = time.time() - start_time
                
                result = {
                    "timestamp": datetime.now().isoformat(),
                    "method": method,
                    "url": url,
                    "status_code": response.status_code,
                    "response_time": round(response_time * 1000, 2),
                    "headers": dict(response.headers),
                    "success": 200 <= response.status_code < 300,
                    "attempt": attempt
                }
                
                try:
                    result["response_json"] = response.json()
                except:
                    result["response_text"] = response.text
                
                # 执行后置钩子
                for hook in self.post_hooks:
                    hook(result)
                
                self.test_results.append(result)
                return result
                
            except Exception as e:
                response_time = time.time() - start_time
                error_result = {
                    "timestamp": datetime.now().isoformat(),
                    "method": method,
                    "url": url,
                    "status_code": None,
                    "response_time": round(response_time * 1000, 2),
                    "error": str(e),
                    "success": False,
                    "attempt": attempt
                }
                
                if attempt == self.retries:
                    # 执行后置钩子（即使失败）
                    for hook in self.post_hooks:
                        hook(error_result)
                    
                    self.test_results.append(error_result)
                    return error_result
                
                attempt += 1
                logger.warning(f"Request failed (attempt {attempt}/{self.retries}): {str(e)}. Retrying in {self.retry_delay}s...")
                time.sleep(self.retry_delay)
    
    def get(self, endpoint, **kwargs):
        return self.request("GET", endpoint, **kwargs)
    
    def post(self, endpoint, **kwargs):
        return self.request("POST", endpoint, **kwargs)
    
    def put(self, endpoint, **kwargs):
        return self.request("PUT", endpoint, **kwargs)
    
    def delete(self, endpoint, **kwargs):
        return self.request("DELETE", endpoint, **kwargs)
    
    def patch(self, endpoint, **kwargs):
        return self.request("PATCH", endpoint, **kwargs)
    
    def set_auth(self, method, credentials):
        self.auth_method = method
        self.auth_credentials = credentials
    
    def add_pre_hook(self, hook):
        self.pre_hooks.append(hook)
    
    def add_post_hook(self, hook):
        self.post_hooks.append(hook)
    
    def set_variable(self, name, value):
        self.variables[name] = value
    
    def get_variable(self, name):
        return self.variables.get(name)
    
    def add_environment(self, name, config):
        self.environments[name] = config
    
    def switch_environment(self, name):
        if name not in self.environments:
            logger.error(f"Environment '{name}' not found")
            return False
        
        config = self.environments[name]
        self.base_url = config.get('base_url', self.base_url)
        self.timeout = config.get('timeout', self.timeout)
        self.retries = config.get('retries', self.retries)
        self.retry_delay = config.get('retry_delay', self.retry_delay)
        
        if 'auth' in config:
            auth_config = config['auth']
            self.set_auth(auth_config['method'], auth_config['credentials'])
        
        if 'variables' in config:
            self.variables.update(config['variables'])
        
        self.current_environment = name
        logger.info(f"Switched to environment: {name}")
        return True
    
    def validate_response(self, response, expected_status=None, expected_json=None, expected_headers=None, expected_body=None):
        validation_results = {
            "status_code_match": True,
            "json_match": True,
            "headers_match": True,
            "body_match": True,
            "errors": []
        }
        
        if expected_status is not None:
            if response.get("status_code") != expected_status:
                validation_results["status_code_match"] = False
                validation_results["errors"].append(
                    f"Expected status code {expected_status}, got {response.get('status_code')}"
                )
        
        if expected_json is not None:
            response_json = response.get("response_json")
            if response_json != expected_json:
                validation_results["json_match"] = False
                validation_results["errors"].append(
                    f"Expected JSON {expected_json}, got {response_json}"
                )
        
        if expected_headers is not None:
            response_headers = response.get("headers", {})
            for key, value in expected_headers.items():
                if key.lower() not in response_headers:
                    validation_results["headers_match"] = False
                    validation_results["errors"].append(
                        f"Expected header {key} not found"
                    )
                elif response_headers[key.lower()] != value:
                    validation_results["headers_match"] = False
                    validation_results["errors"].append(
                        f"Expected header {key} to be {value}, got {response_headers[key.lower()]}"
                    )
        
        if expected_body is not None:
            response_body = response.get("response_text") or json.dumps(response.get("response_json"))
            if response_body != expected_body:
                validation_results["body_match"] = False
                validation_results["errors"].append(
                    f"Expected body {expected_body}, got {response_body}"
                )
        
        return validation_results
    
    def assert_response(self, response, **assertions):
        """高级断言系统"""
        errors = []
        
        # 状态码断言
        if 'status_code' in assertions:
            expected_status = assertions['status_code']
            actual_status = response.get('status_code')
            if actual_status != expected_status:
                errors.append(f"Status code assertion failed: expected {expected_status}, got {actual_status}")
        
        # JSON字段断言
        if 'json' in assertions:
            expected_json = assertions['json']
            actual_json = response.get('response_json')
            if actual_json:
                for key, expected_value in expected_json.items():
                    if key not in actual_json:
                        errors.append(f"JSON key '{key}' not found in response")
                    elif actual_json[key] != expected_value:
                        errors.append(f"JSON value for '{key}' failed: expected {expected_value}, got {actual_json[key]}")
            else:
                errors.append("JSON assertion failed: response is not JSON")
        
        # 响应时间断言
        if 'max_response_time' in assertions:
            max_time = assertions['max_response_time']
            actual_time = response.get('response_time')
            if actual_time > max_time:
                errors.append(f"Response time assertion failed: expected <= {max_time}ms, got {actual_time}ms")
        
        # 头部断言
        if 'headers' in assertions:
            expected_headers = assertions['headers']
            actual_headers = response.get('headers', {})
            for key, expected_value in expected_headers.items():
                if key.lower() not in actual_headers:
                    errors.append(f"Header '{key}' not found in response")
                elif actual_headers[key.lower()] != expected_value:
                    errors.append(f"Header '{key}' value failed: expected {expected_value}, got {actual_headers[key.lower()]}")
        
        # 自定义断言
        if 'custom' in assertions:
            custom_assertion = assertions['custom']
            try:
                if not custom_assertion(response):
                    errors.append("Custom assertion failed")
            except Exception as e:
                errors.append(f"Custom assertion error: {str(e)}")
        
        return {
            "passed": len(errors) == 0,
            "errors": errors
        }
    
    def add_test_case(self, suite_name, test_name, method, endpoint, **kwargs):
        if suite_name not in self.test_suites:
            self.test_suites[suite_name] = {}
        
        self.test_suites[suite_name][test_name] = {
            "method": method,
            "endpoint": endpoint,
            **kwargs
        }
    
    def add_data_driven_test(self, suite_name, test_name, method, endpoint, data_set, **kwargs):
        """添加数据驱动测试"""
        if suite_name not in self.test_suites:
            self.test_suites[suite_name] = {}
        
        self.test_suites[suite_name][test_name] = {
            "method": method,
            "endpoint": endpoint,
            "data_set": data_set,
            **kwargs
        }
    
    def run_test_suite(self, suite_name, concurrency=1):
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
                    for key, value in data.items():
                        self.set_variable(f"data_{key}", value)
                    
                    # 渲染模板
                    rendered_endpoint = self.render_template(endpoint)
                    test_kwargs = {k: v for k, v in test_data.items() if k not in ["method", "endpoint", "data_set"]}
                    
                    # 渲染kwargs中的模板
                    if 'json' in test_kwargs:
                        test_kwargs['json'] = json.loads(self.render_template(json.dumps(test_kwargs['json'])))
                    if 'data' in test_kwargs:
                        test_kwargs['data'] = self.render_template(test_kwargs['data'])
                    
                    logger.info(f"Running data-driven test: {test_name}[{i+1}] - {method} {rendered_endpoint}")
                    result = self.request(method, rendered_endpoint, **test_kwargs)
                    result["test_name"] = f"{test_name}[{i+1}]"
                    data_results.append(result)
                return data_results
            else:
                test_kwargs = {k: v for k, v in test_data.items() if k not in ["method", "endpoint"]}
                logger.info(f"Running test: {test_name} - {method} {endpoint}")
                result = self.request(method, endpoint, **test_kwargs)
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
    
    def run_all_test_suites(self, concurrency=1):
        all_results = []
        for suite_name in self.test_suites:
            logger.info(f"Running test suite: {suite_name}")
            suite_results = self.run_test_suite(suite_name, concurrency)
            all_results.extend(suite_results)
        return all_results
    
    def generate_report(self, format="console", suite_name=None):
        if not self.test_results:
            print("No test results to report.")
            return
        
        # 过滤特定套件的结果
        results_to_report = self.test_results
        if suite_name:
            results_to_report = [r for r in self.test_results if r.get("suite_name") == suite_name]
        
        if format == "console":
            print("\n===== API Test Report =====")
            print(f"Total tests: {len(results_to_report)}")
            print(f"Successful: {sum(1 for r in results_to_report if r['success'])}")
            print(f"Failed: {sum(1 for r in results_to_report if not r['success'])}")
            print(f"Average response time: {sum(r['response_time'] for r in results_to_report) / len(results_to_report):.2f}ms")
            print("\nDetails:")
            
            for i, result in enumerate(results_to_report, 1):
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
        
        elif format == "json":
            report_file = f"api_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(results_to_report, f, ensure_ascii=False, indent=2)
            print(f"JSON report generated: {report_file}")
        
        elif format == "csv":
            report_file = f"api_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            with open(report_file, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['timestamp', 'test_name', 'method', 'url', 'status_code', 'response_time', 'success', 'error', 'attempt']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for result in results_to_report:
                    row = {
                        'timestamp': result.get('timestamp'),
                        'test_name': result.get('test_name', ''),
                        'method': result.get('method'),
                        'url': result.get('url'),
                        'status_code': result.get('status_code'),
                        'response_time': result.get('response_time'),
                        'success': result.get('success'),
                        'error': result.get('error', ''),
                        'attempt': result.get('attempt', 0)
                    }
                    writer.writerow(row)
            print(f"CSV report generated: {report_file}")
    
    def clear_results(self):
        self.test_results = []
    
    def save_test_suites(self, filename):
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.test_suites, f, ensure_ascii=False, indent=2)
        print(f"Test suites saved to: {filename}")
    
    def load_test_suites(self, filename):
        with open(filename, 'r', encoding='utf-8') as f:
            self.test_suites = json.load(f)
        print(f"Test suites loaded from: {filename}")
    
    def performance_test(self, method, endpoint, iterations=10, concurrency=1, **kwargs):
        results = []
        
        def run_test():
            start_time = time.time()
            result = self.request(method, endpoint, **kwargs)
            result['iteration_time'] = time.time() - start_time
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
        if results:
            response_times = [r['response_time'] for r in results]
            avg_time = sum(response_times) / len(response_times)
            min_time = min(response_times)
            max_time = max(response_times)
            
            print("\n===== Performance Test Report =====")
            print(f"Total iterations: {iterations}")
            print(f"Concurrency: {concurrency}")
            print(f"Average response time: {avg_time:.2f}ms")
            print(f"Minimum response time: {min_time:.2f}ms")
            print(f"Maximum response time: {max_time:.2f}ms")
            print(f"Success rate: {sum(1 for r in results if r['success']) / len(results) * 100:.2f}%")
        
        return results

def example_usage():
    print("===== API Test Tool Example =====")
    
    # Initialize the tool
    api = APITestTool(base_url="https://jsonplaceholder.typicode.com", retries=2, retry_delay=1)
    
    # Test GET request
    print("\n1. Testing GET /posts/1")
    response = api.get("/posts/1")
    validation = api.validate_response(response, expected_status=200)
    print(f"Validation: {validation}")
    
    # Test POST request
    print("\n2. Testing POST /posts")
    post_data = {
        "title": "Test Title",
        "body": "Test Body",
        "userId": 1
    }
    response = api.post("/posts", json=post_data)
    validation = api.validate_response(response, expected_status=201)
    print(f"Validation: {validation}")
    
    # Test PUT request
    print("\n3. Testing PUT /posts/1")
    put_data = {
        "id": 1,
        "title": "Updated Title",
        "body": "Updated Body",
        "userId": 1
    }
    response = api.put("/posts/1", json=put_data)
    validation = api.validate_response(response, expected_status=200)
    print(f"Validation: {validation}")
    
    # Test DELETE request
    print("\n4. Testing DELETE /posts/1")
    response = api.delete("/posts/1")
    validation = api.validate_response(response, expected_status=200)
    print(f"Validation: {validation}")
    
    # Test with test suite
    print("\n5. Testing with test suite")
    api.add_test_case("UserPosts", "GetPost1", "GET", "/posts/1")
    api.add_test_case("UserPosts", "CreatePost", "POST", "/posts", json={"title": "Test", "body": "Test", "userId": 1})
    api.add_test_case("UserPosts", "UpdatePost", "PUT", "/posts/1", json={"id": 1, "title": "Updated", "body": "Updated", "userId": 1})
    api.add_test_case("UserPosts", "DeletePost", "DELETE", "/posts/1")
    
    # Run test suite with concurrency
    print("\n6. Running test suite with concurrency=2")
    suite_results = api.run_test_suite("UserPosts", concurrency=2)
    
    # Run performance test
    print("\n7. Running performance test")
    api.performance_test("GET", "/posts/1", iterations=5, concurrency=2)
    
    # Generate reports
    print("\n8. Generating reports...")
    api.generate_report(format="console")
    api.generate_report(format="json")
    api.generate_report(format="csv")
    
    # Save and load test suites
    print("\n9. Saving test suites")
    api.save_test_suites("test_suites.json")
    
    # Clear results and load test suites
    api.clear_results()
    print("\n10. Loading test suites")
    api.load_test_suites("test_suites.json")
    print(f"Loaded test suites: {list(api.test_suites.keys())}")

def main():
    parser = argparse.ArgumentParser(description='API Test Tool')
    parser.add_argument('--base-url', help='Base URL for API requests')
    parser.add_argument('--timeout', type=int, default=30, help='Request timeout in seconds')
    parser.add_argument('--retries', type=int, default=0, help='Number of retries for failed requests')
    parser.add_argument('--retry-delay', type=float, default=1, help='Delay between retries in seconds')
    parser.add_argument('--test-file', help='JSON file with test suites')
    parser.add_argument('--concurrency', type=int, default=1, help='Number of concurrent requests')
    parser.add_argument('--format', choices=['console', 'json', 'csv'], default='console', help='Report format')
    
    args = parser.parse_args()
    
    api = APITestTool(
        base_url=args.base_url,
        timeout=args.timeout,
        retries=args.retries,
        retry_delay=args.retry_delay
    )
    
    if args.test_file:
        api.load_test_suites(args.test_file)
        api.run_all_test_suites(concurrency=args.concurrency)
        api.generate_report(format=args.format)
    else:
        # Run example usage if no test file provided
        example_usage()

if __name__ == "__main__":
    main()
