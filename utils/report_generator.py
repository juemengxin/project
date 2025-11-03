import os
from datetime import datetime
from jinja2 import Template

class ReportGenerator:
    """测试报告生成器"""
    
    def __init__(self):
        self.report_dir = 'reports'
        os.makedirs(self.report_dir, exist_ok=True)
    
    def generate_html_report(self, test_result, test_id):
        """生成HTML测试报告"""
        
        # 报告数据
        report_data = {
            'test_id': test_id,
            'test_type': test_result.get('type', 'unknown'),
            'timestamp': datetime.fromtimestamp(test_result.get('timestamp', 0)),
            'status': test_result.get('status', 'unknown'),
            'tests_run': test_result.get('results', {}).get('tests_run', 0),
            'failures': test_result.get('results', {}).get('failures', 0),
            'errors': test_result.get('results', {}).get('errors', 0),
            'skipped': test_result.get('results', {}).get('skipped', 0),
            'success': test_result.get('results', {}).get('success', False),
            'failure_messages': test_result.get('results', {}).get('failure_messages', []),
            'error_messages': test_result.get('results', {}).get('error_messages', []),
            'error': test_result.get('error', '')
        }
        
        # 计算通过率
        total = report_data['tests_run']
        passed = total - report_data['failures'] - report_data['errors']
        report_data['pass_rate'] = (passed / total * 100) if total > 0 else 0
        
        # HTML模板
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>测试报告 - {{ test_id }}</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                .header { background: #f5f5f5; padding: 20px; border-radius: 5px; }
                .summary { margin: 20px 0; }
                .success { color: green; }
                .failure { color: red; }
                .error { color: orange; }
                .details { margin-top: 20px; }
                table { width: 100%; border-collapse: collapse; }
                th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                th { background-color: #f2f2f2; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>自动化测试报告</h1>
                <p>测试ID: {{ test_id }}</p>
                <p>测试类型: {{ test_type }}</p>
                <p>执行时间: {{ timestamp.strftime('%Y-%m-%d %H:%M:%S') }}</p>
            </div>
            
            <div class="summary">
                <h2>测试概要</h2>
                <p>总用例数: {{ tests_run }}</p>
                <p>通过: <span class="success">{{ tests_run - failures - errors }}</span></p>
                <p>失败: <span class="failure">{{ failures }}</span></p>
                <p>错误: <span class="error">{{ errors }}</span></p>
                <p>跳过: {{ skipped }}</p>
                <p>通过率: <strong>{{ "%.2f"|format(pass_rate) }}%</strong></p>
                <p>测试状态: 
                    {% if success %}
                        <span class="success">通过</span>
                    {% else %}
                        <span class="failure">失败</span>
                    {% endif %}
                </p>
            </div>
            
            {% if failure_messages or error_messages %}
            <div class="details">
                <h2>详细结果</h2>
                
                {% if failure_messages %}
                <h3>失败用例:</h3>
                <ul>
                    {% for message in failure_messages %}
                    <li class="failure">{{ message }}</li>
                    {% endfor %}
                </ul>
                {% endif %}
                
                {% if error_messages %}
                <h3>错误用例:</h3>
                <ul>
                    {% for message in error_messages %}
                    <li class="error">{{ message }}</li>
                    {% endfor %}
                </ul>
                {% endif %}
            </div>
            {% endif %}
            
            {% if error %}
            <div class="details">
                <h2>执行错误</h2>
                <p class="error">{{ error }}</p>
            </div>
            {% endif %}
        </body>
        </html>
        """
        
        # 渲染模板
        template = Template(html_template)
        html_content = template.render(**report_data)
        
        # 保存报告
        report_path = os.path.join(self.report_dir, f'report_{test_id}.html')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return report_path