import jinja2
import os
from typing import Dict, Any

class TemplateRenderer:
    def __init__(self):
        self.jinja_env = jinja2.Environment(loader=jinja2.BaseLoader())
    
    def render(self, template_string: str, context: Dict[str, Any] = None) -> str:
        """渲染模板字符串
        
        Args:
            template_string: 模板字符串
            context: 渲染上下文
            
        Returns:
            渲染后的字符串
        """
        if not context:
            context = {}
        
        # 合并环境变量到上下文
        context.update(os.environ)
        
        template = self.jinja_env.from_string(template_string)
        return template.render(context)
    
    def render_dict(self, data: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """渲染字典中的模板
        
        Args:
            data: 包含模板的字典
            context: 渲染上下文
            
        Returns:
            渲染后的字典
        """
        if not context:
            context = {}
        
        def _render_value(value):
            if isinstance(value, str):
                return self.render(value, context)
            elif isinstance(value, dict):
                return {k: _render_value(v) for k, v in value.items()}
            elif isinstance(value, list):
                return [_render_value(item) for item in value]
            else:
                return value
        
        return _render_value(data)
