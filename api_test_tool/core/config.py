import yaml
import json
import os
from typing import Dict, Any, Optional
from api_test_tool.core.logger import logger
from api_test_tool.core.error_handling import ConfigError

class ConfigManager:
    def __init__(self):
        self.config = {}
    
    def load_config(self, config_file: str) -> bool:
        """加载配置文件
        
        Args:
            config_file: 配置文件路径
            
        Returns:
            是否加载成功
        """
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                if config_file.endswith('.yaml') or config_file.endswith('.yml'):
                    self.config = yaml.safe_load(f)
                elif config_file.endswith('.json'):
                    self.config = json.load(f)
                else:
                    error_msg = f"Unsupported config file format: {config_file}"
                    logger.error(error_msg)
                    raise ConfigError(error_msg)
                    return False
            logger.info(f"Config loaded from: {config_file}")
            return True
        except Exception as e:
            error_msg = f"Failed to load config: {str(e)}"
            logger.error(error_msg)
            raise ConfigError(error_msg)
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值
        
        Args:
            key: 配置键，支持点号分隔的路径
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """设置配置值
        
        Args:
            key: 配置键，支持点号分隔的路径
            value: 配置值
        """
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def save_config(self, config_file: str) -> bool:
        """保存配置到文件
        
        Args:
            config_file: 配置文件路径
            
        Returns:
            是否保存成功
        """
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                if config_file.endswith('.yaml') or config_file.endswith('.yml'):
                    yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
                elif config_file.endswith('.json'):
                    json.dump(self.config, f, ensure_ascii=False, indent=2)
                else:
                    error_msg = f"Unsupported config file format: {config_file}"
                    logger.error(error_msg)
                    raise ConfigError(error_msg)
                    return False
            logger.info(f"Config saved to: {config_file}")
            return True
        except Exception as e:
            error_msg = f"Failed to save config: {str(e)}"
            logger.error(error_msg)
            raise ConfigError(error_msg)
            return False
    
    def get_config(self) -> Dict[str, Any]:
        """获取完整配置
        
        Returns:
            完整配置字典
        """
        return self.config
