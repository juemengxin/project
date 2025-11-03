# utils/drivers/app_driver.py
from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from utils.logger import setup_logger
from core.exceptions import DriverInitializationError, DeviceNotConnected
import time

class AppDriverManager:
    """App驱动管理器"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.logger = setup_logger('app_driver_manager')
            self.driver = None
            self._initialized = True
    
    def get_driver(self, capabilities=None):
        """获取Appium驱动实例"""
        if self.driver is not None:
            return self.driver
        
        try:
            self.logger.info("正在创建Appium驱动...")
            
            # 默认配置
            default_capabilities = {
                'platformName': 'Android',
                'platformVersion': '11.0',
                'deviceName': 'Android Emulator',
                'automationName': 'UiAutomator2',
                'appPackage': 'com.baidu.searchbox',
                'appActivity': 'com.baidu.searchbox.SplashActivity',
                'noReset': False,
                'fullReset': False
            }
            
            # 合并用户配置
            if capabilities:
                default_capabilities.update(capabilities)
            
            # Appium服务器地址
            appium_server = 'http://localhost:4723'
            
            self.driver = webdriver.Remote(appium_server, default_capabilities)
            self.logger.info("Appium驱动创建成功")
            return self.driver
            
        except Exception as e:
            self.logger.error(f"创建Appium驱动失败: {str(e)}")
            raise DriverInitializationError(f"Appium驱动初始化失败: {str(e)}")
    
    def quit_driver(self):
        """退出驱动"""
        if self.driver:
            try:
                self.driver.quit()
                self.driver = None
                self.logger.info("Appium驱动已退出")
            except Exception as e:
                self.logger.error(f"退出Appium驱动失败: {str(e)}")
    
    def take_screenshot(self, filename):
        """截图"""
        if self.driver:
            try:
                self.driver.save_screenshot(filename)
                self.logger.info(f"App截图已保存: {filename}")
                return True
            except Exception as e:
                self.logger.error(f"App截图失败: {str(e)}")
                return False
        return False
    
    def swipe(self, start_x, start_y, end_x, end_y, duration=800):
        """滑动操作"""
        if self.driver:
            try:
                self.driver.swipe(start_x, start_y, end_x, end_y, duration)
                self.logger.info(f"执行滑动操作: ({start_x}, {start_y}) -> ({end_x}, {end_y})")
                return True
            except Exception as e:
                self.logger.error(f"滑动操作失败: {str(e)}")
                return False
        return False
    
    def tap(self, x, y):
        """点击坐标"""
        if self.driver:
            try:
                self.driver.tap([(x, y)])
                self.logger.info(f"点击坐标: ({x}, {y})")
                return True
            except Exception as e:
                self.logger.error(f"点击操作失败: {str(e)}")
                return False
        return False