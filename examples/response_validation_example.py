#!/usr/bin/env python3
"""API Test Tool Response Validation Example"""

from api_test_tool import RequestHandler, ResponseValidator

if __name__ == "__main__":
    print("===== API Test Tool Response Validation Example =====")
    
    # 初始化请求处理器
    request_handler = RequestHandler(base_url="https://jsonplaceholder.typicode.com")
    
    # 1. 测试基本验证
    print("\n1. Basic Validation")
    response = request_handler.get("/posts/1")
    
    # 验证状态码
    status_valid = ResponseValidator.validate_status_code(response, 200)
    print(f"Status code validation: {status_valid}")
    
    # 验证响应时间
    time_valid = ResponseValidator.validate_response_time(response, 5000)
    print(f"Response time validation: {time_valid} ({response['response_time']}ms)")
    
    # 2. 测试完整验证
    print("\n2. Complete Validation")
    validation_result = ResponseValidator.validate_response(
        response,
        expected_status=200,
        expected_json={
            "userId": 1,
            "id": 1
        },
        max_response_time=5000,
        expected_headers={"Content-Type": "application/json; charset=utf-8"}
    )
    
    print(f"Validation result: {validation_result['valid']}")
    if not validation_result['valid']:
        print(f"Errors: {validation_result['errors']}")
    print(f"Details: {validation_result['details']}")
    
    # 3. 测试自定义验证
    print("\n3. Custom Validation")
    
    def custom_validator(resp):
        """自定义验证函数"""
        # 验证响应中包含特定字段
        response_json = resp.get('response_json', {})
        return 'title' in response_json and 'body' in response_json
    
    validation_result = ResponseValidator.validate_response(
        response,
        expected_status=200,
        custom_validators=[custom_validator]
    )
    
    print(f"Custom validation result: {validation_result['valid']}")
    if not validation_result['valid']:
        print(f"Errors: {validation_result['errors']}")
    
    # 4. 测试失败验证
    print("\n4. Failed Validation")
    validation_result = ResponseValidator.validate_response(
        response,
        expected_status=404,  # 故意设置错误的状态码
        expected_json={"userId": 999}  # 故意设置错误的用户ID
    )
    
    print(f"Validation result: {validation_result['valid']}")
    if not validation_result['valid']:
        print(f"Errors: {validation_result['errors']}")
    
    print("\nResponse validation example completed!")
