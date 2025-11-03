from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from utils.logger import setup_logger
import time
import os

class BasePage:
    """优化的页面对象基类"""
    
    def __init__(self, driver, timeout=10):
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)
        self.logger = setup_logger(self.__class__.__name__)
        
        # 创建截图目录
        os.makedirs('screenshots', exist_ok=True)
    
    def find_element(self, locator, timeout=None):
        """查找元素（支持多种定位方式）"""
        wait = WebDriverWait(self.driver, timeout or self.timeout)
        try:
            element = wait.until(EC.presence_of_element_located(locator))
            self.logger.debug(f"找到元素: {locator}")
            return element
        except TimeoutException:
            self.logger.error(f"查找元素超时: {locator}")
            raise
    
    def find_elements(self, locator, timeout=None):
        """查找多个元素"""
        wait = WebDriverWait(self.driver, timeout or self.timeout)
        try:
            elements = wait.until(EC.presence_of_all_elements_located(locator))
            self.logger.debug(f"找到 {len(elements)} 个元素: {locator}")
            return elements
        except TimeoutException:
            self.logger.warning(f"查找多个元素超时: {locator}")
            return []
    
    def click(self, locator, timeout=None):
        """点击元素"""
        try:
            element = self.find_element(locator, timeout)
            element.click()
            self.logger.info(f"点击元素: {locator}")
        except Exception as e:
            self.logger.error(f"点击元素失败: {locator}, 错误: {str(e)}")
            raise
    
    def input_text(self, locator, text, clear_first=True, timeout=None):
        """输入文本"""
        try:
            element = self.find_element(locator, timeout)
            if clear_first:
                element.clear()
            element.send_keys(text)
            self.logger.info(f"在元素 {locator} 输入文本: {text}")
        except Exception as e:
            self.logger.error(f"输入文本失败: {locator}, 错误: {str(e)}")
            raise
    
    def get_text(self, locator, timeout=None):
        """获取元素文本"""
        try:
            element = self.find_element(locator, timeout)
            text = element.text
            self.logger.debug(f"获取元素 {locator} 的文本: {text}")
            return text
        except Exception as e:
            self.logger.error(f"获取元素文本失败: {locator}, 错误: {str(e)}")
            raise
    
    def wait_for_element_visible(self, locator, timeout=None):
        """等待元素可见"""
        wait = WebDriverWait(self.driver, timeout or self.timeout)
        try:
            element = wait.until(EC.visibility_of_element_located(locator))
            self.logger.debug(f"元素可见: {locator}")
            return element
        except TimeoutException:
            self.logger.error(f"等待元素可见超时: {locator}")
            raise
    
    def wait_for_element_clickable(self, locator, timeout=None):
        """等待元素可点击"""
        wait = WebDriverWait(self.driver, timeout or self.timeout)
        try:
            element = wait.until(EC.element_to_be_clickable(locator))
            self.logger.debug(f"元素可点击: {locator}")
            return element
        except TimeoutException:
            self.logger.error(f"等待元素可点击超时: {locator}")
            raise
    
    def take_screenshot(self, name=None):
        """截图"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        if name is None:
            name = self.__class__.__name__
        
        filename = f"screenshots/{name}_{timestamp}.png"
        
        try:
            self.driver.save_screenshot(filename)
            self.logger.info(f"截图已保存: {filename}")
            return filename
        except Exception as e:
            self.logger.error(f"截图失败: {str(e)}")
            return None
    
    def execute_script(self, script, *args):
        """执行JavaScript脚本"""
        try:
            result = self.driver.execute_script(script, *args)
            self.logger.debug(f"执行JavaScript脚本: {script}")
            return result
        except Exception as e:
            self.logger.error(f"执行JavaScript脚本失败: {script}, 错误: {str(e)}")
            raise
    
    def switch_to_frame(self, locator):
        """切换到iframe"""
        try:
            frame_element = self.find_element(locator)
            self.driver.switch_to.frame(frame_element)
            self.logger.info(f"切换到iframe: {locator}")
        except Exception as e:
            self.logger.error(f"切换iframe失败: {locator}, 错误: {str(e)}")
            raise
    
    def switch_to_default_content(self):
        """切换回默认内容"""
        self.driver.switch_to.default_content()
        self.logger.debug("切换回默认内容")