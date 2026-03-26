from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import threading
from typing import Dict, Any, Callable, Optional
import re

class MockRequestHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, routes=None, **kwargs):
        self.routes = routes or {}
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        self._handle_request('GET')
    
    def do_POST(self):
        self._handle_request('POST')
    
    def do_PUT(self):
        self._handle_request('PUT')
    
    def do_DELETE(self):
        self._handle_request('DELETE')
    
    def do_PATCH(self):
        self._handle_request('PATCH')
    
    def _handle_request(self, method):
        # 读取请求体
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8') if content_length else ''
        
        # 解析请求体
        try:
            body_json = json.loads(body) if body else {}
        except json.JSONDecodeError:
            body_json = {}
        
        # 查找匹配的路由
        for route_pattern, handlers in self.routes.items():
            if method in handlers:
                match = re.match(route_pattern, self.path)
                if match:
                    handler = handlers[method]
                    
                    # 调用处理函数
                    if callable(handler):
                        response = handler(self.path, body_json, self.headers)
                    else:
                        response = handler
                    
                    # 发送响应
                    self._send_response(response)
                    return
        
        # 没有匹配的路由
        self._send_response({"status": 404, "body": {"error": "Not Found"}})
    
    def _send_response(self, response):
        status = response.get('status', 200)
        body = response.get('body', {})
        headers = response.get('headers', {})
        
        self.send_response(status)
        
        # 发送头部
        self.send_header('Content-Type', 'application/json')
        for key, value in headers.items():
            self.send_header(key, value)
        self.end_headers()
        
        # 发送响应体
        self.wfile.write(json.dumps(body).encode('utf-8'))
    
    def log_message(self, format, *args):
        # 禁用默认的日志输出
        pass

class MockServer:
    def __init__(self, host='localhost', port=8000):
        self.host = host
        self.port = port
        self.routes = {}
        self.server = None
        self.server_thread = None
    
    def add_route(self, path_pattern: str, method: str, handler: Callable[[str, Dict[str, Any], Dict[str, str]], Dict[str, Any]]):
        """添加路由
        
        Args:
            path_pattern: 路径模式，支持正则表达式
            method: HTTP方法
            handler: 处理函数，接收路径、请求体和头部，返回响应
        """
        if path_pattern not in self.routes:
            self.routes[path_pattern] = {}
        self.routes[path_pattern][method] = handler
    
    def add_response(self, path_pattern: str, method: str, status: int, body: Dict[str, Any], headers: Dict[str, str] = None):
        """添加简单的响应
        
        Args:
            path_pattern: 路径模式，支持正则表达式
            method: HTTP方法
            status: 状态码
            body: 响应体
            headers: 响应头部
        """
        response = {
            "status": status,
            "body": body,
            "headers": headers or {}
        }
        self.add_route(path_pattern, method, lambda *args: response)
    
    def start(self):
        """启动Mock服务"""
        def handler_factory(routes):
            def create_handler(*args, **kwargs):
                return MockRequestHandler(*args, routes=routes, **kwargs)
            return create_handler
        
        self.server = HTTPServer((self.host, self.port), handler_factory(self.routes))
        self.server_thread = threading.Thread(target=self.server.serve_forever)
        self.server_thread.daemon = True
        self.server_thread.start()
        print(f"Mock server started at http://{self.host}:{self.port}")
    
    def stop(self):
        """停止Mock服务"""
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
        if self.server_thread:
            self.server_thread.join()
            self.server_thread = None
        print("Mock server stopped")
    
    def get_url(self) -> str:
        """获取Mock服务的URL
        
        Returns:
            Mock服务的URL
        """
        return f"http://{self.host}:{self.port}"
