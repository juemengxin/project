# test_cases/web/tests/test_baidu.py
import unittest
import time
from utils.drivers.web_driver import WebDriverManager
from test_cases.web.pages.baidu_page import BaiduPage
from utils.logger import setup_logger

class TestBaiduSearch(unittest.TestCase):
    """百度搜索功能测试"""
    
    def setUp(self):
        self.logger = setup_logger('test_baidu')
        self.driver_manager = WebDriverManager()
        self.driver = self.driver_manager.get_driver(headless=True)
        self.baidu_page = BaiduPage(self.driver)
        
    def tearDown(self):
        self.driver_manager.quit_driver()
    
    def test_basic_search(self):
        """测试基本搜索功能"""
        self.logger.info("测试基本搜索功能")
        self.baidu_page.open()
        self.baidu_page.search("接口自动化测试")
        self.assertTrue(self.baidu_page.is_search_successful())
    
    def test_search_with_enter(self):
        """测试回车键搜索"""
        self.logger.info("测试回车键搜索")
        self.baidu_page.open()
        self.baidu_page.search("Python自动化测试", use_button=False)
        self.assertTrue(self.baidu_page.is_search_successful())
    
    def test_empty_search(self):
        """测试空搜索"""
        self.logger.info("测试空搜索")
        self.baidu_page.open()
        self.baidu_page.search("")
        current_url = self.driver.current_url
        self.assertIn('baidu.com', current_url)

class TestBaiduAdvanced(unittest.TestCase):
    """百度高级功能测试"""
    
    def setUp(self):
        self.driver_manager = WebDriverManager()
        self.driver = self.driver_manager.get_driver(headless=True)
        self.baidu_page = BaiduPage(self.driver)
        self.logger = setup_logger('test_baidu_advanced')
    
    def tearDown(self):
        self.driver_manager.quit_driver()
    
    def test_page_title(self):
        """测试页面标题"""
        self.logger.info("测试页面标题")
        self.baidu_page.open()
        title = self.baidu_page.get_page_title()
        self.assertIn('百度', title)