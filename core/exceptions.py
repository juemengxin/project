# core/exceptions.py

class TestPlatformException(Exception):
    """测试平台基础异常类"""
    pass

class TestExecutionError(TestPlatformException):
    """测试执行错误异常"""
    pass

class InvalidAPIDocument(TestPlatformException):
    """无效的API文档异常"""
    pass

class DriverInitializationError(TestPlatformException):
    """驱动初始化错误"""
    pass

class TestCaseNotFound(TestPlatformException):
    """测试用例未找到异常"""
    pass

class ConfigurationError(TestPlatformException):
    """配置错误异常"""
    pass

class ReportGenerationError(TestPlatformException):
    """报告生成错误异常"""
    pass

class APIParseError(TestPlatformException):
    """API解析错误异常"""
    pass

class BrowserNotSupported(TestPlatformException):
    """浏览器不支持异常"""
    pass

class DeviceNotConnected(TestPlatformException):
    """设备未连接异常"""
    pass

class ElementNotFound(TestPlatformException):
    """元素未找到异常"""
    pass

class TimeoutException(TestPlatformException):
    """超时异常"""
    pass