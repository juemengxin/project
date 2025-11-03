# utils/report_diagnostic.py
import os
import json
from utils.logger import setup_logger

def diagnose_report_issues():
    """诊断报告生成问题"""
    logger = setup_logger('report_diagnostic')
    
    print("🔍 开始诊断报告生成问题...")
    print("=" * 50)
    
    # 检查报告目录
    report_dir = 'reports'
    if os.path.exists(report_dir):
        print(f"✅ 报告目录存在: {report_dir}")
        files = os.listdir(report_dir)
        if files:
            print(f"📁 目录中的文件:")
            for file in files:
                file_path = os.path.join(report_dir, file)
                file_size = os.path.getsize(file_path)
                print(f"   - {file} ({file_size} bytes)")
        else:
            print(f"⚠️  报告目录为空")
    else:
        print(f"❌ 报告目录不存在: {report_dir}")
        os.makedirs(report_dir, exist_ok=True)
        print(f"📁 已创建报告目录")
    
    # 检查测试结果存储
    print(f"\n📋 检查测试结果存储...")
    try:
        from app import app
        if hasattr(app, 'test_results'):
            test_count = len(app.test_results)
            print(f"✅ 内存中的测试结果: {test_count} 个")
            for test_id, result in app.test_results.items():
                print(f"   - {test_id}: {result.get('status', 'unknown')}")
        else:
            print(f"❌ 测试结果存储未初始化")
    except Exception as e:
        print(f"❌ 检查测试结果失败: {e}")
    
    # 检查报告服务
    print(f"\n🔧 检查报告服务...")
    try:
        from services.report_service import ReportService
        report_service = ReportService()
        print(f"✅ 报告服务初始化成功")
        
        # 测试报告生成
        test_result = {
            'type': 'web',
            'status': 'completed',
            'timestamp': 1700000000,
            'results': {
                'tests_run': 5,
                'failures': 1,
                'errors': 0,
                'skipped': 0,
                'success': False,
                'execution_time': 12.5,
                'failure_details': [
                    {
                        'test_case': 'test_example',
                        'error_message': '示例错误信息'
                    }
                ],
                'error_details': []
            },
            'config': {
                'browser': 'chrome',
                'headless': True
            }
        }
        
        test_id = 'diagnostic_test'
        report_path = report_service.generate_html_report(test_result, test_id)
        print(f"✅ 测试报告生成成功: {report_path}")
        
    except Exception as e:
        print(f"❌ 报告服务测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 50)
    print("诊断完成")

if __name__ == '__main__':
    diagnose_report_issues()