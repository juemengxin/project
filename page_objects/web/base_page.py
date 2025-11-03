from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from core.logger import logger

class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.logger = logger
    
    def find_element(self, locator, timeout=10):
        """查找元素"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
            self.logger.debug(f"找到元素: {locator}")
            return element
        except TimeoutException:
            self.logger.error(f"查找元素超时: {locator}")
            raise
    
    def click(self, locator):
        """点击元素"""
        element = self.find_element(locator)
        element.click()
        self.logger.info(f"点击元素: {locator}")
    
    def input_text(self, locator, text):
        """输入文本"""
        element = self.find_element(locator)
        element.clear()
        element.send_keys(text)
        self.logger.info(f"在元素 {locator} 输入文本: {text}")
    
    def get_text(self, locator):
        """获取元素文本"""
        element = self.find_element(locator)
        text = element.text
        self.logger.debug(f"获取元素文本: {locator} -> {text}")
        return text
    
    def wait_for_element_visible(self, locator, timeout=10):
        """等待元素可见"""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator)
            )
            self.logger.debug(f"元素可见: {locator}")
            return True
        except TimeoutException:
            self.logger.error(f"等待元素可见超时: {locator}")
            return False