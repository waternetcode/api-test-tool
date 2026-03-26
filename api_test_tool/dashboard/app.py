from flask import Flask, render_template, request, jsonify, redirect, url_for
import os
import sys
import json
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from api_test_tool import (
    RequestHandler, TestSuiteManager, ReportGenerator, 
    ConfigManager, DatabaseManager, MockServer, ResponseValidator
)

app = Flask(__name__)
app.secret_key = 'your-secret-key'

# 全局变量
test_suite_manager = TestSuiteManager()
config_manager = ConfigManager()
mock_server = None

# 加载配置
try:
    config_manager.load_config('config.yaml')
except Exception as e:
    print(f"Failed to load config: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/test-suites')
def test_suites():
    suites = test_suite_manager.get_suites()
    return render_template('test_suites.html', suites=suites)

@app.route('/add-test-case', methods=['POST'])
def add_test_case():
    suite_name = request.form.get('suite_name')
    test_name = request.form.get('test_name')
    method = request.form.get('method')
    endpoint = request.form.get('endpoint')
    json_data = request.form.get('json_data')
    
    # 解析JSON数据
    json_payload = None
    if json_data:
        try:
            json_payload = json.loads(json_data)
        except:
            pass
    
    test_suite_manager.add_test_case(suite_name, test_name, method, endpoint, json=json_payload)
    return redirect(url_for('test_suites'))

@app.route('/run-suite/<suite_name>', methods=['POST'])
def run_suite(suite_name):
    base_url = request.form.get('base_url', config_manager.get('api.base_url', 'https://jsonplaceholder.typicode.com'))
    request_handler = RequestHandler(base_url=base_url)
    results = test_suite_manager.run_test_suite(suite_name, request_handler)
    
    # 生成报告
    report_generator = ReportGenerator()
    report = report_generator.generate_report(results, format="json")
    
    return jsonify({
        'success': True,
        'results': results,
        'report': report
    })

@app.route('/config')
def config():
    config_data = config_manager.get_config()
    return render_template('config.html', config=config_data)

@app.route('/update-config', methods=['POST'])
def update_config():
    for key, value in request.form.items():
        # 处理嵌套配置
        if '.' in key:
            config_manager.set(key, value)
        else:
            config_manager.set(key, value)
    
    config_manager.save_config('config.yaml')
    return redirect(url_for('config'))

@app.route('/mock-server')
def mock_server_page():
    global mock_server
    server_status = 'stopped'
    server_url = ''
    if mock_server and mock_server.is_running:
        server_status = 'running'
        server_url = mock_server.get_url()
    
    return render_template('mock_server.html', status=server_status, url=server_url)

@app.route('/start-mock-server', methods=['POST'])
def start_mock_server():
    global mock_server
    port = int(request.form.get('port', 8080))
    
    if mock_server and mock_server.is_running:
        mock_server.stop()
    
    mock_server = MockServer(port=port)
    mock_server.start()
    
    return jsonify({
        'success': True,
        'url': mock_server.get_url()
    })

@app.route('/stop-mock-server', methods=['POST'])
def stop_mock_server():
    global mock_server
    if mock_server and mock_server.is_running:
        mock_server.stop()
    
    return jsonify({'success': True})

@app.route('/add-mock-response', methods=['POST'])
def add_mock_response():
    global mock_server
    endpoint = request.form.get('endpoint')
    method = request.form.get('method')
    status_code = int(request.form.get('status_code', 200))
    response_data = request.form.get('response_data')
    
    try:
        response_json = json.loads(response_data)
        if mock_server and mock_server.is_running:
            mock_server.add_response(endpoint, method, status_code, response_json)
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'message': 'Mock server is not running'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/performance-test', methods=['POST'])
def performance_test():
    endpoint = request.form.get('endpoint')
    method = request.form.get('method', 'GET')
    iterations = int(request.form.get('iterations', 10))
    concurrency = int(request.form.get('concurrency', 2))
    
    base_url = config_manager.get('api.base_url', 'https://jsonplaceholder.typicode.com')
    request_handler = RequestHandler(base_url=base_url)
    
    # 简单的性能测试实现
    import time
    import concurrent.futures
    
    results = []
    start_time = time.time()
    
    def run_test():
        response = request_handler.request(method, endpoint)
        return response
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as executor:
        future_to_test = {executor.submit(run_test): i for i in range(iterations)}
        for future in concurrent.futures.as_completed(future_to_test):
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                results.append({'error': str(e)})
    
    end_time = time.time()
    total_time = end_time - start_time
    
    # 计算性能指标
    successful = sum(1 for r in results if isinstance(r, dict) and r.get('success', False))
    avg_response_time = sum(r.get('response_time', 0) for r in results if isinstance(r, dict)) / len(results) if results else 0
    
    performance_report = {
        'total_iterations': iterations,
        'concurrency': concurrency,
        'total_time': round(total_time * 1000, 2),
        'average_response_time': round(avg_response_time, 2),
        'success_rate': (successful / iterations) * 100
    }
    
    return jsonify({
        'success': True,
        'report': performance_report
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
