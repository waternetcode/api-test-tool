from typing import Dict, Optional, Any

class VariableManager:
    def __init__(self):
        self.variables = {}
    
    def set_variable(self, name: str, value: Any):
        """设置变量
        
        Args:
            name: 变量名
            value: 变量值
        """
        self.variables[name] = value
    
    def get_variable(self, name: str) -> Optional[Any]:
        """获取变量值
        
        Args:
            name: 变量名
            
        Returns:
            变量值，如果变量不存在则返回None
        """
        return self.variables.get(name)
    
    def remove_variable(self, name: str):
        """删除变量
        
        Args:
            name: 变量名
        """
        if name in self.variables:
            del self.variables[name]
    
    def clear_variables(self):
        """清除所有变量"""
        self.variables.clear()
    
    def get_all_variables(self) -> Dict[str, Any]:
        """获取所有变量
        
        Returns:
            所有变量的字典
        """
        return self.variables.copy()
    
    def update_variables(self, variables: Dict[str, Any]):
        """批量更新变量
        
        Args:
            variables: 变量字典
        """
        self.variables.update(variables)
