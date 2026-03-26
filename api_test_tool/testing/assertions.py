from typing import Dict, List, Any, Callable, Optional

class AssertionManager:
    def validate_response(self, response: Dict[str, Any], expected_status: Optional[int] = None, 
                         expected_json: Optional[Dict[str, Any]] = None, 
                         expected_headers: Optional[Dict[str, str]] = None, 
                         expected_body: Optional[str] = None) -> Dict[str, Any]:
        """验证响应
        
        Args:
            response: 响应字典
            expected_status: 期望的状态码
            expected_json: 期望的JSON响应
            expected_headers: 期望的头部
            expected_body: 期望的响应体
            
        Returns:
            验证结果
        """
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
            import json
            response_body = response.get("response_text") or json.dumps(response.get("response_json"))
            if response_body != expected_body:
                validation_results["body_match"] = False
                validation_results["errors"].append(
                    f"Expected body {expected_body}, got {response_body}"
                )
        
        return validation_results
    
    def assert_response(self, response: Dict[str, Any], **assertions) -> Dict[str, Any]:
        """高级断言系统
        
        Args:
            response: 响应字典
            **assertions: 断言参数
                - status_code: 期望的状态码
                - json: 期望的JSON字段
                - max_response_time: 最大响应时间(ms)
                - headers: 期望的头部
                - custom: 自定义断言函数
            
        Returns:
            断言结果
        """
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
