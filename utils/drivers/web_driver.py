# utils/drivers/web_driver.py
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from utils.logger import setup_logger
from core.exceptions import DriverInitializationError, BrowserNotSupported
import os
import time

class WebDriverManager:
    """Web驱动管理器 - 优化版本"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.logger = setup_logger('web_driver_manager')
            self.driver = None
            self._initialized = True
    
    def get_driver(self, browser_type='chrome', headless=False, options=None):
        """获取WebDriver实例"""
        if self.driver is not None:
            return self.driver
        
        try:
            self.logger.info(f"正在创建 {browser_type} 浏览器驱动...")
            
            if browser_type.lower() == 'chrome':
                self.driver = self._create_chrome_driver(headless, options)
            elif browser_type.lower() == 'firefox':
                self.driver = self._create_firefox_driver(headless, options)
            elif browser_type.lower() == 'safari':
                self.driver = self._create_safari_driver(headless, options)
            else:
                raise BrowserNotSupported(f"不支持的浏览器类型: {browser_type}")
            
            # 设置隐式等待
            self.driver.implicitly_wait(10)
            
            self.logger.info(f"{browser_type} 浏览器驱动创建成功")
            return self.driver
            
        except Exception as e:
            self.logger.error(f"创建WebDriver失败: {str(e)}")
            raise DriverInitializationError(f"浏览器驱动初始化失败: {str(e)}")
    
    def _create_chrome_driver(self, headless=False, options=None):
        """创建Chrome驱动 - 兼容性版本"""
        try:
            # 尝试使用 webdriver-manager（如果可用）
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                from webdriver_manager.core.os_manager import ChromeType
                
                service = ChromeService(ChromeDriverManager().install())
                self.logger.info("使用 webdriver-manager 管理 Chrome 驱动")
            except ImportError:
                # 回退到系统PATH中的驱动
                service = ChromeService()
                self.logger.info("使用系统PATH中的 Chrome 驱动")
            
            chrome_options = options or webdriver.ChromeOptions()
            
            # 基础配置
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--ignore-certificate-errors')
            
            if headless:
                chrome_options.add_argument('--headless')
            
            # 禁用自动化控制标志
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            
            driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # 执行脚本避免检测
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            return driver
            
        except Exception as e:
            self.logger.error(f"创建Chrome驱动失败: {str(e)}")
            # 尝试使用备用方法
            return self._create_chrome_driver_fallback(headless)
    
    def _create_chrome_driver_fallback(self, headless=False):
        """Chrome驱动备用创建方法"""
        try:
            chrome_options = webdriver.ChromeOptions()
            
            # 基础配置
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--window-size=1920,1080')
            
            if headless:
                chrome_options.add_argument('--headless')
            
            # 尝试直接创建驱动（依赖系统PATH中的chromedriver）
            driver = webdriver.Chrome(options=chrome_options)
            return driver
            
        except Exception as e:
            self.logger.error(f"Chrome驱动备用创建方法也失败了: {str(e)}")
            raise DriverInitializationError(f"无法创建Chrome浏览器驱动。请确保已安装Chrome浏览器并在PATH中配置了chromedriver")
    
    def _create_firefox_driver(self, headless=False, options=None):
        """创建Firefox驱动"""
        try:
            # 尝试使用 webdriver-manager（如果可用）
            try:
                from webdriver_manager.firefox import GeckoDriverManager
                service = FirefoxService(GeckoDriverManager().install())
                self.logger.info("使用 webdriver-manager 管理 Firefox 驱动")
            except ImportError:
                # 回退到系统PATH中的驱动
                service = FirefoxService()
                self.logger.info("使用系统PATH中的 Firefox 驱动")
            
            firefox_options = options or webdriver.FirefoxOptions()
            
            if headless:
                firefox_options.add_argument('--headless')
            
            driver = webdriver.Firefox(service=service, options=firefox_options)
            return driver
            
        except Exception as e:
            self.logger.error(f"创建Firefox驱动失败: {str(e)}")
            raise DriverInitializationError(f"无法创建Firefox浏览器驱动: {str(e)}")
    
    def _create_safari_driver(self, headless=False, options=None):
        """创建Safari驱动（仅限macOS）"""
        try:
            # Safari不支持headless模式
            if headless:
                self.logger.warning("Safari浏览器不支持headless模式")
            
            driver = webdriver.Safari()
            return driver
            
        except Exception as e:
            self.logger.error(f"创建Safari驱动失败: {str(e)}")
            raise DriverInitializationError(f"无法创建Safari浏览器驱动: {str(e)}")
    
    def quit_driver(self):
        """退出驱动"""
        if self.driver:
            try:
                self.driver.quit()
                self.driver = None
                self.logger.info("WebDriver已退出")
            except Exception as e:
                self.logger.error(f"退出WebDriver失败: {str(e)}")
    
    def take_screenshot(self, filename):
        """截图"""
        if self.driver:
            try:
                self.driver.save_screenshot(filename)
                self.logger.info(f"截图已保存: {filename}")
                return True
            except Exception as e:
                self.logger.error(f"截图失败: {str(e)}")
                return False
        return False
    
    def get_driver_info(self):
        """获取驱动信息"""
        if self.driver:
            try:
                return {
                    'browser_name': self.driver.name,
                    'browser_version': self.driver.capabilities.get('browserVersion', 'unknown'),
                    'platform': self.driver.capabilities.get('platformName', 'unknown')
                }
            except Exception as e:
                self.logger.error(f"获取驱动信息失败: {str(e)}")
                return {}
        return {}
    
    def wait_for_element(self, locator, timeout=10):
        """等待元素出现"""
        if self.driver:
            try:
                element = WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located(locator)
                )
                return element
            except Exception as e:
                self.logger.error(f"等待元素超时: {locator}, 错误: {str(e)}")
                raise
        return None
    
    def get_current_url(self):
        """获取当前URL"""
        if self.driver:
            return self.driver.current_url
        return None
    
    def refresh_page(self):
        """刷新页面"""
        if self.driver:
            self.driver.refresh()
            self.logger.info("页面已刷新")