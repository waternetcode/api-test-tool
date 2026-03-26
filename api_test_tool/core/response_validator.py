from typing import Dict, Any, List, Callable, Optional
from api_test_tool.core.logger import logger

class ResponseValidator:
    """API响应验证器"""
    
    @staticmethod
    def validate_response(response: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """验证API响应
        
        Args:
            response: API响应字典
            **kwargs: 验证参数
                - expected_status: 期望的状态码
                - expected_json: 期望的JSON响应
                - expected_headers: 期望的头部信息
                - max_response_time: 最大响应时间(ms)
                - custom_validators: 自定义验证函数列表
                - expected_text: 期望的文本响应
                - expected_success: 期望的成功状态
        
        Returns:
            验证结果字典
        """
        results = {
            "valid": True,
            "errors": [],
            "details": {}
        }
        
        # 验证状态码
        expected_status = kwargs.get('expected_status')
        if expected_status is not None:
            if response.get('status_code') != expected_status:
                error_msg = f"Expected status code {expected_status}, got {response.get('status_code')}"
                results['valid'] = False
                results['errors'].append(error_msg)
            results['details']['status_code'] = {
                "expected": expected_status,
                "actual": response.get('status_code'),
                "valid": response.get('status_code') == expected_status
            }
        
        # 验证成功状态
        expected_success = kwargs.get('expected_success')
        if expected_success is not None:
            actual_success = response.get('success')
            if actual_success != expected_success:
                error_msg = f"Expected success status {expected_success}, got {actual_success}"
                results['valid'] = False
                results['errors'].append(error_msg)
            results['details']['success'] = {
                "expected": expected_success,
                "actual": actual_success,
                "valid": actual_success == expected_success
            }
        
        # 验证响应时间
        max_response_time = kwargs.get('max_response_time')
        if max_response_time is not None:
            response_time = response.get('response_time', 0)
            if response_time > max_response_time:
                error_msg = f"Response time {response_time}ms exceeds maximum {max_response_time}ms"
                results['valid'] = False
                results['errors'].append(error_msg)
            results['details']['response_time'] = {
                "actual": response_time,
                "max": max_response_time,
                "valid": response_time <= max_response_time
            }
        
        # 验证JSON响应
        expected_json = kwargs.get('expected_json')
        if expected_json is not None:
            response_json = response.get('response_json')
            if response_json is None:
                error_msg = "Expected JSON response, but got None"
                results['valid'] = False
                results['errors'].append(error_msg)
                results['details']['json'] = {
                    "expected": expected_json,
                    "actual": response_json,
                    "valid": False
                }
            else:
                json_valid, json_errors = ResponseValidator._validate_json(expected_json, response_json)
                if not json_valid:
                    results['valid'] = False
                    results['errors'].extend(json_errors)
                results['details']['json'] = {
                    "expected": expected_json,
                    "actual": response_json,
                    "valid": json_valid
                }
        
        # 验证文本响应
        expected_text = kwargs.get('expected_text')
        if expected_text is not None:
            response_text = response.get('response_text')
            if response_text != expected_text:
                error_msg = f"Expected text '{expected_text}', got '{response_text}'"
                results['valid'] = False
                results['errors'].append(error_msg)
            results['details']['text'] = {
                "expected": expected_text,
                "actual": response_text,
                "valid": response_text == expected_text
            }
        
        # 验证头部信息
        expected_headers = kwargs.get('expected_headers')
        if expected_headers is not None:
            response_headers = response.get('headers', {})
            for key, expected_value in expected_headers.items():
                actual_value = response_headers.get(key)
                if actual_value != expected_value:
                    error_msg = f"Expected header {key}='{expected_value}', got '{actual_value}'"
                    results['valid'] = False
                    results['errors'].append(error_msg)
            results['details']['headers'] = {
                "expected": expected_headers,
                "actual": response_headers,
                "valid": all(response_headers.get(key) == value for key, value in expected_headers.items())
            }
        
        # 执行自定义验证函数
        custom_validators = kwargs.get('custom_validators', [])
        for validator in custom_validators:
            if callable(validator):
                try:
                    validator_result = validator(response)
                    if not validator_result:
                        error_msg = f"Custom validator failed"
                        results['valid'] = False
                        results['errors'].append(error_msg)
                except Exception as e:
                    error_msg = f"Custom validator error: {str(e)}"
                    results['valid'] = False
                    results['errors'].append(error_msg)
        
        logger.debug(f"Response validation results: {results}")
        return results
    
    @staticmethod
    def _validate_json(expected: Dict[str, Any], actual: Dict[str, Any]) -> tuple[bool, List[str]]:
        """验证JSON响应
        
        Args:
            expected: 期望的JSON
            actual: 实际的JSON
            
        Returns:
            (是否验证通过, 错误信息列表)
        """
        errors = []
        
        for key, expected_value in expected.items():
            if key not in actual:
                errors.append(f"Key '{key}' not found in response")
                continue
            
            actual_value = actual[key]
            if isinstance(expected_value, dict) and isinstance(actual_value, dict):
                # 递归验证嵌套字典
                nested_valid, nested_errors = ResponseValidator._validate_json(expected_value, actual_value)
                if not nested_valid:
                    errors.extend([f"{key}.{error}" for error in nested_errors])
            elif isinstance(expected_value, list) and isinstance(actual_value, list):
                # 验证列表
                if len(expected_value) != len(actual_value):
                    errors.append(f"List length mismatch for key '{key}': expected {len(expected_value)}, got {len(actual_value)}")
                else:
                    for i, (exp_item, act_item) in enumerate(zip(expected_value, actual_value)):
                        if isinstance(exp_item, dict) and isinstance(act_item, dict):
                            nested_valid, nested_errors = ResponseValidator._validate_json(exp_item, act_item)
                            if not nested_valid:
                                errors.extend([f"{key}[{i}].{error}" for error in nested_errors])
                        elif exp_item != act_item:
                            errors.append(f"Mismatch at {key}[{i}]: expected {exp_item}, got {act_item}")
            elif expected_value != actual_value:
                errors.append(f"Mismatch for key '{key}': expected {expected_value}, got {actual_value}")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_status_code(response: Dict[str, Any], expected_status: int) -> bool:
        """验证状态码
        
        Args:
            response: API响应
            expected_status: 期望的状态码
            
        Returns:
            是否验证通过
        """
        return response.get('status_code') == expected_status
    
    @staticmethod
    def validate_json(response: Dict[str, Any], expected_json: Dict[str, Any]) -> bool:
        """验证JSON响应
        
        Args:
            response: API响应
            expected_json: 期望的JSON
            
        Returns:
            是否验证通过
        """
        response_json = response.get('response_json')
        if response_json is None:
            return False
        
        valid, _ = ResponseValidator._validate_json(expected_json, response_json)
        return valid
    
    @staticmethod
    def validate_response_time(response: Dict[str, Any], max_response_time: float) -> bool:
        """验证响应时间
        
        Args:
            response: API响应
            max_response_time: 最大响应时间(ms)
            
        Returns:
            是否验证通过
        """
        response_time = response.get('response_time', 0)
        return response_time <= max_response_time
