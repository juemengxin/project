from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from utils.logger import setup_logger
import time

class BaseAppPage:
    """APP页面对象基类"""
    
    def __init__(self, driver):
        self.driver = driver
        self.logger = setup_logger('app_test')
    
    def find_element(self, locator):
        """查找元素"""
        try:
            element = self.driver.find_element(*locator)
            self.logger.info(f"找到APP元素: {locator}")
            return element
        except Exception as e:
            self.logger.error(f"查找APP元素失败: {locator}, 错误: {str(e)}")
            raise
    
    def click(self, locator):
        """点击元素"""
        try:
            element = self.find_element(locator)
            element.click()
            self.logger.info(f"点击APP元素: {locator}")
        except Exception as e:
            self.logger.error(f"点击APP元素失败: {locator}, 错误: {str(e)}")
            raise
    
    def input_text(self, locator, text):
        """输入文本"""
        try:
            element = self.find_element(locator)
            element.clear()
            element.send_keys(text)
            self.logger.info(f"在APP元素 {locator} 输入文本: {text}")
        except Exception as e:
            self.logger.error(f"APP输入文本失败: {locator}, 错误: {str(e)}")
            raise
    
    def swipe(self, start_x, start_y, end_x, end_y, duration=800):
        """滑动操作"""
        try:
            self.driver.swipe(start_x, start_y, end_x, end_y, duration)
            self.logger.info(f"执行滑动操作: ({start_x}, {start_y}) -> ({end_x}, {end_y})")
        except Exception as e:
            self.logger.error(f"滑动操作失败: {str(e)}")
            raise
    
    def take_screenshot(self, name):
        """截图"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"screenshots/{name}_{timestamp}.png"
        self.driver.save_screenshot(filename)
        self.logger.info(f"APP截图已保存: {filename}")
        return filename