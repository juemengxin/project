from flask import Blueprint, request, jsonify, render_template
import threading
from services.test_service import TestService
from utils.helpers import generate_test_id

web_bp = Blueprint('web', __name__)

@web_bp.route('/test', methods=['GET'])
def web_test_page():
    """WEB测试页面"""
    return render_template('web_test.html')

@web_bp.route('/run', methods=['POST'])
def run_web_tests():
    """执行WEB测试"""
    try:
        data = request.get_json() or {}
        test_config = data.get('config', {})
        test_cases = data.get('test_cases', [])
        
        test_id = generate_test_id()
        
        def execute_tests():
            try:
                test_service = TestService('web')
                results = test_service.execute_tests(test_cases, test_config)
                
                # 存储测试结果
                TestResultStorage.store(test_id, {
                    'type': 'web',
                    'results': results,
                    'config': test_config,
                    'status': 'completed',
                    'timestamp': time.time()
                })
                
            except Exception as e:
                TestResultStorage.store(test_id, {
                    'type': 'web',
                    'error': str(e),
                    'status': 'failed',
                    'timestamp': time.time()
                })
        
        # 异步执行测试
        thread = threading.Thread(target=execute_tests)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'test_id': test_id,
            'message': 'WEB测试已开始执行'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'启动WEB测试失败: {str(e)}'
        }), 500

@web_bp.route('/status/<test_id>')
def get_web_test_status(test_id):
    """获取WEB测试状态"""
    result = TestResultStorage.get(test_id)
    if not result:
        return jsonify({'success': False, 'error': '测试不存在'}), 404
    
    return jsonify({
        'success': True,
        'status': result.get('status'),
        'results': result.get('results'),
        'error': result.get('error')
    })

@web_bp.route('/cases')
def get_web_test_cases():
    """获取可用的WEB测试用例"""
    try:
        test_service = TestService('web')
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