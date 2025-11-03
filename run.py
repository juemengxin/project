# run.py
#!/usr/bin/env python3
"""
测试平台启动脚本
"""
import os
import sys
import webbrowser
import threading
import time

def check_dependencies():
    """检查依赖是否安装"""
    required_packages = [
        'flask', 'selenium', 'jinja2', 'pyyaml', 'requests'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ 缺少必要的依赖包:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n请运行以下命令安装依赖:")
        print("pip3 install flask selenium jinja2 pyyaml requests")
        return False
    
    print("✅ 所有依赖包已安装")
    return True

def create_directories():
    """创建必要的目录"""
    directories = [
        'logs', 'reports', 'screenshots', 'uploads',
        'test_cases/web/tests', 'test_cases/web/pages',
        'test_cases/app/tests', 'test_cases/app/pages',
        'utils/drivers', 'services', 'core', 'database'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    print("✅ 目录结构创建完成")

def open_browser():
    """打开浏览器"""
    time.sleep(2)  # 等待应用启动
    webbrowser.open('http://localhost:5000')

def main():
    """主函数"""
    print("🚀 启动接口自动化测试平台")
    print("=" * 50)
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 创建目录
    create_directories()
    
    # 导入并启动应用
    try:
        from app import app
        
        print("✅ 应用初始化完成")
        print("🌐 启动Web服务器...")
        
        # 在后台线程中打开浏览器
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
        
        # 启动Flask应用
        app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
        
    except Exception as e:
        print(f"❌ 启动失败: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()