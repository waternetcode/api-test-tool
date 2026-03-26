import base64
from typing import Optional, Tuple, Union

class AuthManager:
    def __init__(self):
        self.auth_method = None
        self.auth_credentials = None
    
    def set_auth(self, method: str, credentials: Union[str, Tuple[str, str]]):
        """设置认证方式和凭证
        
        Args:
            method: 认证方式，支持 'basic', 'bearer', 'api_key'
            credentials: 认证凭证
                - basic: (username, password)
                - bearer: token字符串
                - api_key: (header_name, api_key)
        """
        self.auth_method = method
        self.auth_credentials = credentials
    
    def apply_auth(self, kwargs: dict) -> dict:
        """将认证信息应用到请求参数中
        
        Args:
            kwargs: 请求参数字典
            
        Returns:
            应用了认证信息的请求参数字典
        """
        if not self.auth_method:
            return kwargs
        
        headers = kwargs.get('headers', {})
        
        if self.auth_method == 'basic':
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
        
        elif self.auth_method == 'oauth2':
            token = self.auth_credentials
            headers['Authorization'] = f"Bearer {token}"
        
        kwargs['headers'] = headers
        return kwargs
    
    def clear_auth(self):
        """清除认证信息"""
        self.auth_method = None
        self.auth_credentials = None
