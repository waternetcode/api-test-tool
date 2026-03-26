import os
from typing import Dict, Optional, Any
import logging

logger = logging.getLogger(__name__)

class EnvironmentManager:
    def __init__(self):
        self.environments = {}
        self.current_environment = None
        self.base_url = None
        self.timeout = 30
        self.retries = 0
        self.retry_delay = 1
    
    def add_environment(self, name: str, config: Dict[str, Any]):
        """添加环境配置
        
        Args:
            name: 环境名称
            config: 环境配置字典，可包含以下字段：
                - base_url: API基础URL
                - timeout: 请求超时时间
                - retries: 失败重试次数
                - retry_delay: 重试延迟时间
                - auth: 认证配置
                - variables: 环境变量
        """
        self.environments[name] = config
        logger.info(f"Added environment: {name}")
    
    def switch_environment(self, name: str) -> bool:
        """切换到指定环境
        
        Args:
            name: 环境名称
            
        Returns:
            是否切换成功
        """
        if name not in self.environments:
            logger.error(f"Environment '{name}' not found")
            return False
        
        config = self.environments[name]
        self.base_url = config.get('base_url', self.base_url)
        self.timeout = config.get('timeout', self.timeout)
        self.retries = config.get('retries', self.retries)
        self.retry_delay = config.get('retry_delay', self.retry_delay)
        
        self.current_environment = name
        logger.info(f"Switched to environment: {name}")
        return True
    
    def get_environment(self, name: str) -> Optional[Dict[str, Any]]:
        """获取环境配置
        
        Args:
            name: 环境名称
            
        Returns:
            环境配置字典
        """
        return self.environments.get(name)
    
    def list_environments(self) -> list:
        """列出所有环境
        
        Returns:
            环境名称列表
        """
        return list(self.environments.keys())
    
    def remove_environment(self, name: str):
        """删除环境
        
        Args:
            name: 环境名称
        """
        if name in self.environments:
            del self.environments[name]
            logger.info(f"Removed environment: {name}")
            if self.current_environment == name:
                self.current_environment = None
    
    def get_current_environment(self) -> Optional[str]:
        """获取当前环境名称
        
        Returns:
            当前环境名称
        """
        return self.current_environment
