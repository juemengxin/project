# app.py
from flask import Flask, render_template, request, jsonify, send_file
import os
import time
from datetime import datetime

import uuid
import os
import json
from datetime import datetime
from config import config
from core.exceptions import TestExecutionError, InvalidAPIDocument
from services.test_service import TestService
from services.report_service import ReportService
from services.api_service import APIService
from utils.logger import setup_logger
from database.db_session import db_manager

def create_app(config_name='default'):
    """应用工厂函数"""
    app = Flask(__name__)
    app_config = config[config_name]
    app.config.from_object(app_config)
    
    # 创建必要的目录
    create_directories()
    
    # 初始化数据库
    db_manager.initialize_database()
    
    # 设置日志
    app.logger = setup_logger('flask_app')
    
    # 存储测试结果（临时方案，生产环境建议使用数据库）
    app.test_results = {}
    
    return app

def create_directories():
    """创建必要的目录"""
    directories = ['logs', 'reports', 'screenshots', 'uploads', 'static/temp']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

app = create_app()

@app.route('/')
def index():
    """首页"""
    return render_template('index.html')

@app.route('/web_test')
def web_test():
    """WEB测试页面"""
    return render_template('web_test.html')

@app.route('/app_test')
def app_test():
    """APP测试页面"""
    return render_template('app_test.html')

# 在 app.py 中添加以下路由

@app.route('/api_test')
def api_test():
    """API测试页面"""
    return render_template('api_test.html')

# 添加获取APP测试用例的路由
@app.route('/api/app_cases')
def get_app_test_cases():
    """获取APP测试用例"""
    try:
        test_service = TestService('app')
        cases = test_service.get_available_test_cases()
        
        return jsonify({
            'success': True,
            'test_cases': cases
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'获取APP测试用例失败: {str(e)}'
        }), 500
    
@app.route('/reports')
def reports():
    """测试报告页面"""
    return render_template('report.html')

@app.route('/api/generate_cases', methods=['POST'])
def generate_test_cases():
    """根据接口文档生成测试用例"""
    try:
        api_doc = request.json.get('api_doc')
        if not api_doc:
            return jsonify({'success': False, 'error': '未提供接口文档'})
        
        api_service = APIService()
        test_cases = api_service.generate_test_cases(api_doc)
        
        return jsonify({
            'success': True, 
            'test_cases': test_cases,
            'message': f'成功生成 {len(test_cases)} 个测试用例'
        })
    except InvalidAPIDocument as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': f'生成测试用例失败: {str(e)}'}), 500

@app.route('/api/run_web_tests', methods=['POST'])
def run_web_tests():
    """执行WEB测试"""
    return _run_tests('web')

@app.route('/api/run_app_tests', methods=['POST'])
def run_app_tests():
    """执行APP测试"""
    return _run_tests('app')

def _run_tests(test_type):
    """执行测试的通用函数"""
    import threading
    
    try:
        data = request.get_json() or {}
        test_cases = data.get('test_cases', [])
        config = data.get('config', {})
        
        test_id = f"{test_type}_{int(time.time())}"
        
        def execute_tests():
            try:
                test_service = TestService(test_type)
                results = test_service.execute_tests(test_cases, config)
                
                app.test_results[test_id] = {
                    'type': test_type,
                    'results': results,
                    'config': config,
                    'status': 'completed',
                    'timestamp': time.time()
                }
                
            except TestExecutionError as e:
                app.test_results[test_id] = {
                    'type': test_type,
                    'error': str(e),
                    'status': 'failed',
                    'timestamp': time.time()
                }
            except Exception as e:
                app.test_results[test_id] = {
                    'type': test_type,
                    'error': f'测试执行异常: {str(e)}',
                    'status': 'failed',
                    'timestamp': time.time()
                }
        
        # 异步执行测试
        thread = threading.Thread(target=execute_tests)
        thread.daemon = True
        thread.start()
        
        # 立即返回测试ID
        app.test_results[test_id] = {
            'type': test_type,
            'status': 'running',
            'timestamp': time.time()
        }
        
        return jsonify({
            'success': True,
            'test_id': test_id,
            'message': f'{test_type.upper()}测试已开始执行'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'启动测试失败: {str(e)}'
        }), 500

@app.route('/api/test_status/<test_id>')
def get_test_status(test_id):
    """获取测试状态"""
    result = app.test_results.get(test_id)
    if not result:
        return jsonify({'success': False, 'error': '测试不存在'}), 404
    
    return jsonify({
        'success': True,
        'status': result.get('status'),
        'results': result.get('results'),
        'error': result.get('error')
    })

# 在 app.py 中确保WEB测试API正常工作

@app.route('/api/web_cases')
def get_web_test_cases():
    """获取WEB测试用例 - 完全修复版"""
    try:
        app.logger.info("开始获取WEB测试用例")
        
        # 确保测试服务可以正常工作
        test_service = TestService('web')
        cases = test_service.get_available_test_cases()
        
        app.logger.info(f"成功获取 {len(cases)} 个WEB测试用例")
        for case in cases:
            app.logger.info(f"WEB用例: {case['name']} - {case['file']}")
        
        return jsonify({
            'success': True,
            'test_cases': cases,
            'count': len(cases),
            'message': f'找到 {len(cases)} 个测试用例'
        })
        
    except Exception as e:
        app.logger.error(f"获取WEB测试用例失败: {str(e)}")
        import traceback
        app.logger.error(traceback.format_exc())
        
        return jsonify({
            'success': False,
            'error': f'获取WEB测试用例失败: {str(e)}',
            'test_cases': [],
            'count': 0
        }), 500
    
def _get_test_cases(test_type):
    """获取测试用例的通用函数"""
    try:
        test_service = TestService(test_type)
        cases = test_service.get_available_test_cases()
        
        return jsonify({
            'success': True,
            'test_cases': cases
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'获取测试用例失败: {str(e)}'
        }), 500

@app.route('/health')
def health_check():
    """健康检查接口"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': '资源未找到',
        'message': str(error)
    }), 404

@app.errorhandler(500)
def internal_error(error):
    app.logger.error(f"服务器内部错误: {str(error)}")
    return jsonify({
        'success': False,
        'error': '服务器内部错误',
        'message': '请查看日志获取详细信息'
    }), 500

# 报告相关的新路由
@app.route('/api/reports')
def get_all_reports():
    """获取所有测试报告列表"""
    try:
        reports = []
        # 扫描报告目录
        if os.path.exists('reports'):
            for file in os.listdir('reports'):
                if file.startswith('report_') and file.endswith('.html'):
                    report_id = file[7:-5]  # 移除'report_'前缀和'.html'后缀
                    file_path = os.path.join('reports', file)
                    created_time = os.path.getctime(file_path)
                    
                    # 这里可以解析报告文件获取更多信息
                    reports.append({
                        'id': report_id,
                        'file': file,
                        'created_time': created_time,
                        'type': 'web' if 'web' in report_id else 'app' if 'app' in report_id else 'api'
                    })
        
        # 按创建时间排序
        reports.sort(key=lambda x: x['created_time'], reverse=True)
        
        return jsonify({
            'success': True,
            'reports': reports
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'获取报告列表失败: {str(e)}'
        }), 500

@app.route('/api/reports/<report_id>')
def get_report_details(report_id):
    """获取报告详情"""
    try:
        report_path = f'reports/report_{report_id}.html'
        if not os.path.exists(report_path):
            return jsonify({'success': False, 'error': '报告不存在'}), 404
        
        # 这里可以返回报告的JSON数据
        json_path = f'reports/data_{report_id}.json'
        if os.path.exists(json_path):
            with open(json_path, 'r', encoding='utf-8') as f:
                report_data = json.load(f)
            return jsonify({'success': True, 'report': report_data})
        else:
            return jsonify({'success': True, 'report': {'id': report_id}})
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'获取报告详情失败: {str(e)}'
        }), 500

# 测试用例存储（生产环境建议使用数据库）
test_cases_storage = {}

@app.route('/testcase_manage')
def testcase_manage():
    """测试用例管理页面"""
    return render_template('testcase_manage.html')

@app.route('/api/all_test_cases')
def get_all_test_cases():
    """获取所有测试用例"""
    try:
        # 合并动态添加的测试用例和文件系统中的测试用例
        all_cases = []
        
        # 添加动态创建的测试用例
        for case_id, case_data in test_cases_storage.items():
            all_cases.append({
                'id': case_id,
                'name': case_data.get('name', ''),
                'type': case_data.get('type', ''),
                'description': case_data.get('description', ''),
                'code': case_data.get('code', ''),
                'tags': case_data.get('tags', ''),
                'file_name': case_data.get('file_name', 'dynamic_case.py'),
                'created_at': case_data.get('created_at', time.time()),
                'active': case_data.get('active', True)
            })
        
        # 添加文件系统中的测试用例
        all_cases.extend(get_file_based_test_cases())
        
        return jsonify({
            'success': True,
            'test_cases': all_cases
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'获取测试用例失败: {str(e)}'
        }), 500

@app.route('/api/generate_report/<test_id>')
def generate_report(test_id):
    """生成测试报告 - 修复版"""
    try:
        # 检查测试结果是否存在
        result = app.test_results.get(test_id)
        if not result:
            return jsonify({
                'success': False, 
                'error': '测试结果不存在，请先执行测试'
            }), 404
        
        # 确保测试已完成
        if result.get('status') != 'completed':
            return jsonify({
                'success': False,
                'error': f'测试尚未完成，当前状态: {result.get("status")}'
            }), 400
        
        # 生成报告
        report_service = ReportService()
        report_path = report_service.generate_html_report(result, test_id)
        
        # 验证报告文件是否生成
        if not os.path.exists(report_path):
            return jsonify({
                'success': False,
                'error': '报告文件生成失败'
            }), 500
        
        return jsonify({
            'success': True,
            'report_url': f'/api/download_report/{test_id}',
            'report_path': report_path,
            'message': '测试报告生成成功'
        })
        
    except Exception as e:
        app.logger.error(f"生成报告失败: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'生成报告失败: {str(e)}'
        }), 500

@app.route('/api/download_report/<test_id>')
def download_report(test_id):
    """下载测试报告 - 修复版"""
    try:
        report_path = f'reports/report_{test_id}.html'
        
        # 检查报告文件是否存在
        if not os.path.exists(report_path):
            app.logger.error(f"报告文件不存在: {report_path}")
            return jsonify({
                'success': False,
                'error': '报告文件不存在，请先生成报告'
            }), 404
        
        # 检查文件大小
        file_size = os.path.getsize(report_path)
        if file_size == 0:
            app.logger.error(f"报告文件为空: {report_path}")
            return jsonify({
                'success': False,
                'error': '报告文件为空'
            }), 500
        
        app.logger.info(f"成功发送报告文件: {report_path} ({file_size} bytes)")
        return send_file(report_path, as_attachment=True)
        
    except Exception as e:
        app.logger.error(f"下载报告失败: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'下载报告失败: {str(e)}'
        }), 500

@app.route('/api/view_report/<test_id>')
def view_report(test_id):
    """在线查看测试报告 - 新增功能"""
    try:
        report_path = f'reports/report_{test_id}.html'
        
        if not os.path.exists(report_path):
            return jsonify({
                'success': False,
                'error': '报告文件不存在'
            }), 404
        
        # 读取HTML内容并返回
        with open(report_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        return html_content
        
    except Exception as e:
        app.logger.error(f"查看报告失败: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'查看报告失败: {str(e)}'
        }), 500

@app.route('/api/report_status/<test_id>')
def report_status(test_id):
    """检查报告状态 - 新增功能"""
    try:
        # 检查测试结果状态
        test_result = app.test_results.get(test_id)
        if not test_result:
            return jsonify({
                'success': False,
                'error': '测试不存在'
            }), 404
        
        # 检查报告文件状态
        report_path = f'reports/report_{test_id}.html'
        report_exists = os.path.exists(report_path)
        
        return jsonify({
            'success': True,
            'test_status': test_result.get('status'),
            'report_exists': report_exists,
            'report_path': report_path if report_exists else None,
            'test_result': {
                'type': test_result.get('type'),
                'timestamp': test_result.get('timestamp'),
                'has_results': 'results' in test_result
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'检查报告状态失败: {str(e)}'
        }), 500
    
def get_file_based_test_cases():
    """获取基于文件的测试用例"""
    file_cases = []
    
    # WEB测试用例
    web_test_dir = 'test_cases/web/tests'
    if os.path.exists(web_test_dir):
        for file in os.listdir(web_test_dir):
            if file.startswith('test_') and file.endswith('.py'):
                file_cases.append({
                    'id': f"file_web_{file}",
                    'name': file[:-3],  # 移除.py后缀
                    'type': 'web',
                    'description': get_test_case_description('web', file),
                    'file_name': file,
                    'created_at': os.path.getctime(os.path.join(web_test_dir, file)),
                    'active': True
                })
    
    # APP测试用例
    app_test_dir = 'test_cases/app/tests'
    if os.path.exists(app_test_dir):
        for file in os.listdir(app_test_dir):
            if file.startswith('test_') and file.endswith('.py'):
                file_cases.append({
                    'id': f"file_app_{file}",
                    'name': file[:-3],
                    'type': 'app',
                    'description': get_test_case_description('app', file),
                    'file_name': file,
                    'created_at': os.path.getctime(os.path.join(app_test_dir, file)),
                    'active': True
                })
    
    return file_cases

def get_test_case_description(test_type, file_name):
    """获取测试用例描述"""
    descriptions = {
        'test_baidu.py': '百度搜索功能测试',
        'test_baidu_app.py': '百度APP功能测试'
    }
    return descriptions.get(file_name, '暂无描述')

@app.route('/api/test_cases', methods=['POST'])
def create_test_case():
    """创建测试用例"""
    try:
        data = request.get_json()
        
        # 验证必要字段
        required_fields = ['name', 'type', 'code']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'缺少必要字段: {field}'
                }), 400
        
        # 生成唯一ID
        case_id = str(uuid.uuid4())
        
        # 保存测试用例
        test_cases_storage[case_id] = {
            'id': case_id,
            'name': data['name'],
            'type': data['type'],
            'description': data.get('description', ''),
            'code': data['code'],
            'tags': data.get('tags', ''),
            'file_name': f"dynamic_{case_id[:8]}.py",
            'created_at': time.time(),
            'active': True
        }
        
        # 保存到文件系统（可选）
        save_test_case_to_file(case_id, test_cases_storage[case_id])
        
        return jsonify({
            'success': True,
            'test_case_id': case_id,
            'message': '测试用例创建成功'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'创建测试用例失败: {str(e)}'
        }), 500

def save_test_case_to_file(case_id, case_data):
    """保存测试用例到文件系统"""
    try:
        test_type = case_data['type']
        file_name = case_data['file_name']
        
        # 创建目录
        test_dir = f"test_cases/{test_type}/tests"
        os.makedirs(test_dir, exist_ok=True)
        
        # 写入文件
        file_path = os.path.join(test_dir, file_name)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(case_data['code'])
            
    except Exception as e:
        app.logger.error(f"保存测试用例到文件失败: {str(e)}")

@app.route('/api/test_cases/<case_id>', methods=['PUT'])
def update_test_case(case_id):
    """更新测试用例"""
    try:
        if case_id not in test_cases_storage:
            return jsonify({
                'success': False,
                'error': '测试用例不存在'
            }), 404
        
        data = request.get_json()
        
        # 更新字段
        if 'name' in data:
            test_cases_storage[case_id]['name'] = data['name']
        if 'type' in data:
            test_cases_storage[case_id]['type'] = data['type']
        if 'description' in data:
            test_cases_storage[case_id]['description'] = data['description']
        if 'code' in data:
            test_cases_storage[case_id]['code'] = data['code']
        if 'tags' in data:
            test_cases_storage[case_id]['tags'] = data['tags']
        
        # 更新文件
        save_test_case_to_file(case_id, test_cases_storage[case_id])
        
        return jsonify({
            'success': True,
            'message': '测试用例更新成功'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'更新测试用例失败: {str(e)}'
        }), 500

@app.route('/api/test_cases/<case_id>', methods=['DELETE'])
def delete_test_case(case_id):
    """删除测试用例"""
    try:
        if case_id not in test_cases_storage:
            return jsonify({
                'success': False,
                'error': '测试用例不存在'
            }), 404
        
        # 删除文件（如果存在）
        case_data = test_cases_storage[case_id]
        test_type = case_data['type']
        file_name = case_data['file_name']
        file_path = f"test_cases/{test_type}/tests/{file_name}"
        
        if os.path.exists(file_path):
            os.remove(file_path)
        
        # 从存储中删除
        del test_cases_storage[case_id]
        
        return jsonify({
            'success': True,
            'message': '测试用例删除成功'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'删除测试用例失败: {str(e)}'
        }), 500

@app.route('/api/test_cases/<case_id>', methods=['PATCH'])
def patch_test_case(case_id):
    """部分更新测试用例（如状态切换）"""
    try:
        if case_id not in test_cases_storage:
            return jsonify({
                'success': False,
                'error': '测试用例不存在'
            }), 404
        
        data = request.get_json()
        
        if 'active' in data:
            test_cases_storage[case_id]['active'] = data['active']
        
        return jsonify({
            'success': True,
            'message': '测试用例更新成功'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'更新测试用例失败: {str(e)}'
        }), 500
    
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=app.config['DEBUG'])