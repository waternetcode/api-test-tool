from typing import List, Callable
from api_test_tool.core.logger import logger

class HookManager:
    def __init__(self):
        self.pre_hooks = []
        self.post_hooks = []
    
    def add_pre_hook(self, hook: Callable):
        """添加前置钩子
        
        Args:
            hook: 前置钩子函数，接收 (method, url, kwargs) 参数
        """
        self.pre_hooks.append(hook)
        logger.debug(f"Added pre-hook: {hook.__name__}")
    
    def add_post_hook(self, hook: Callable):
        """添加后置钩子
        
        Args:
            hook: 后置钩子函数，接收 (result) 参数
        """
        self.post_hooks.append(hook)
        logger.debug(f"Added post-hook: {hook.__name__}")
    
    def run_pre_hooks(self, method: str, url: str, kwargs: dict):
        """运行所有前置钩子
        
        Args:
            method: HTTP方法
            url: 请求URL
            kwargs: 请求参数
        """
        logger.debug(f"Running {len(self.pre_hooks)} pre-hooks for {method} {url}")
        for hook in self.pre_hooks:
            hook(method, url, kwargs)
    
    def run_post_hooks(self, result: dict):
        """运行所有后置钩子
        
        Args:
            result: 响应结果
        """
        logger.debug(f"Running {len(self.post_hooks)} post-hooks")
        for hook in self.post_hooks:
            hook(result)
    
    def clear_pre_hooks(self):
        """清除所有前置钩子"""
        self.pre_hooks.clear()
    
    def clear_post_hooks(self):
        """清除所有后置钩子"""
        self.post_hooks.clear()
    
    def clear_all_hooks(self):
        """清除所有钩子"""
        self.clear_pre_hooks()
        self.clear_post_hooks()
