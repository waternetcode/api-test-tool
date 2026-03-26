from typing import Optional, Dict, Any
from api_test_tool.core.logger import logger

class APIError(Exception):
    """API测试工具的基础异常类"""
    def __init__(self, message: str, status_code: Optional[int] = None, response: Optional[Dict[str, Any]] = None):
        self.message = message
        self.status_code = status_code
        self.response = response
        super().__init__(self.message)

class RequestError(APIError):
    """请求错误异常"""
    def __init__(self, message: str, status_code: Optional[int] = None, response: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code, response)
        logger.error(f"RequestError: {message}")

class AuthError(APIError):
    """认证错误异常"""
    def __init__(self, message: str, status_code: Optional[int] = None, response: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code, response)
        logger.error(f"AuthError: {message}")

class ConfigError(APIError):
    """配置错误异常"""
    def __init__(self, message: str):
        super().__init__(message)
        logger.error(f"ConfigError: {message}")

class DatabaseError(APIError):
    """数据库错误异常"""
    def __init__(self, message: str):
        super().__init__(message)
        logger.error(f"DatabaseError: {message}")

class MockServerError(APIError):
    """Mock服务器错误异常"""
    def __init__(self, message: str):
        super().__init__(message)
        logger.error(f"MockServerError: {message}")

class TestError(APIError):
    """测试错误异常"""
    def __init__(self, message: str, test_name: Optional[str] = None):
        self.test_name = test_name
        full_message = f"{message} (Test: {test_name})" if test_name else message
        super().__init__(full_message)
        logger.error(f"TestError: {full_message}")

class ErrorHandler:
    """错误处理器"""
    
    @staticmethod
    def handle_error(error: Exception) -> Dict[str, Any]:
        """处理错误并返回错误信息
        
        Args:
            error: 异常对象
            
        Returns:
            错误信息字典
        """
        if isinstance(error, APIError):
            return {
                "error_type": error.__class__.__name__,
                "message": error.message,
                "status_code": getattr(error, "status_code", None),
                "response": getattr(error, "response", None)
            }
        else:
            logger.error(f"Unexpected error: {str(error)}")
            return {
                "error_type": "UnexpectedError",
                "message": str(error)
            }
