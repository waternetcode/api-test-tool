import requests
import time
import os
from datetime import datetime
from typing import Dict, Optional, Any
from api_test_tool.core.logger import logger

class RequestHandler:
    def __init__(self, base_url=None, timeout=30, retries=0, retry_delay=1):
        self.base_url = base_url or os.environ.get('API_BASE_URL')
        self.timeout = timeout
        self.retries = retries
        self.retry_delay = retry_delay
        self.pre_hooks = []
        self.post_hooks = []
    
    def add_pre_hook(self, hook):
        self.pre_hooks.append(hook)
    
    def add_post_hook(self, hook):
        self.post_hooks.append(hook)
    
    def request(self, method, endpoint, **kwargs):
        attempt = 0
        url = f"{self.base_url}{endpoint}" if self.base_url else endpoint
        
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
    
    def head(self, endpoint, **kwargs):
        return self.request("HEAD", endpoint, **kwargs)
    
    def options(self, endpoint, **kwargs):
        return self.request("OPTIONS", endpoint, **kwargs)
    
    def trace(self, endpoint, **kwargs):
        return self.request("TRACE", endpoint, **kwargs)
    
    def connect(self, endpoint, **kwargs):
        return self.request("CONNECT", endpoint, **kwargs)
