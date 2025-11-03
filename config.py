import os
from datetime import timedelta

class Config:
    """基础配置"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # 数据库配置
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///test_platform.db')
    
    # 文件上传配置
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    UPLOAD_FOLDER = 'uploads'
    ALLOWED_EXTENSIONS = {'json', 'yaml', 'yml'}
    
    # 测试配置
    WEB_TEST_TIMEOUT = int(os.getenv('WEB_TEST_TIMEOUT', '30'))
    APP_TEST_TIMEOUT = int(os.getenv('APP_TEST_TIMEOUT', '60'))
    API_TEST_TIMEOUT = int(os.getenv('API_TEST_TIMEOUT', '10'))
    
    # 浏览器配置
    HEADLESS_MODE = os.getenv('HEADLESS_MODE', 'False').lower() == 'true'
    BROWSER_TYPE = os.getenv('BROWSER_TYPE', 'chrome')
    
    # Appium配置
    APPIUM_SERVER = os.getenv('APPIUM_SERVER', 'http://localhost:4723')
    ANDROID_CAPABILITIES = {
        'platformName': 'Android',
        'platformVersion': os.getenv('ANDROID_VERSION', '11.0'),
        'deviceName': os.getenv('DEVICE_NAME', 'Android Emulator'),
        'automationName': 'UiAutomator2',
        'app': os.getenv('APP_PATH', ''),
        'noReset': False
    }

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}