from .base_page import BasePage
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

class BaiduPage(BasePage):
    """百度页面对象"""
    
    # 元素定位器
    SEARCH_INPUT = (By.ID, 'kw')
    SEARCH_BUTTON = (By.ID, 'su')
    SEARCH_RESULTS = (By.CSS_SELECTOR, '.result.c-container')
    SEARCH_SUGGESTIONS = (By.CSS_SELECTOR, '.bdsug-overflow')
    SETTINGS_MENU = (By.ID, 's-usersetting-top')
    SEARCH_SETTINGS = (By.CLASS_NAME, 'setpref')
    
    def __init__(self, driver):
        super().__init__(driver)
        self.url = "https://www.baidu.com"
    
    def open(self):
        """打开百度首页"""
        self.logger.info("打开百度首页")
        self.driver.get(self.url)
        self.wait_for_page_loaded()
        return self
    
    def wait_for_page_loaded(self, timeout=10):
        """等待页面加载完成"""
        try:
            self.wait_for_element_visible(self.SEARCH_INPUT, timeout)
            self.logger.info("百度首页加载完成")
        except Exception as e:
            self.logger.error(f"百度首页加载失败: {str(e)}")
            raise
    
    def search(self, keyword, use_button=True):
        """
        搜索关键词
        
        Args:
            keyword: 搜索关键词
            use_button: 是否使用搜索按钮（False时使用回车键）
        """
        self.logger.info(f"执行搜索: {keyword}")
        
        # 输入搜索词
        self.input_text(self.SEARCH_INPUT, keyword)
        
        if use_button:
            # 点击搜索按钮
            self.click(self.SEARCH_BUTTON)
        else:
            # 使用回车键
            search_input = self.find_element(self.SEARCH_INPUT)
            search_input.send_keys(Keys.ENTER)
        
        # 等待搜索结果加载
        self.wait_for_search_results()
        
        return self
    
    def wait_for_search_results(self, timeout=10):
        """等待搜索结果加载"""
        try:
            self.wait_for_element_visible(self.SEARCH_RESULTS, timeout)
            self.logger.info("搜索结果加载完成")
        except Exception as e:
            self.logger.warning(f"等待搜索结果超时: {str(e)}")
    
    def get_search_results(self, max_results=10):
        """获取搜索结果"""
        results = self.find_elements(self.SEARCH_RESULTS)
        
        if not results:
            self.logger.warning("未找到搜索结果")
            return []
        
        results_data = []
        for i, result in enumerate(results[:max_results]):
            try:
                title_elem = result.find_element(By.CSS_SELECTOR, 'h3 a')
                title = title_elem.text
                link = title_elem.get_attribute('href')
                
                # 尝试获取描述
                try:
                    desc_elem = result.find_element(By.CSS_SELECTOR, '.c-abstract')
                    description = desc_elem.text
                except NoSuchElementException:
                    description = "无描述"
                
                results_data.append({
                    'index': i + 1,
                    'title': title,
                    'link': link,
                    'description': description
                })
                
            except Exception as e:
                self.logger.warning(f"解析第 {i+1} 个搜索结果失败: {str(e)}")
                continue
        
        self.logger.info(f"获取到 {len(results_data)} 个搜索结果")
        return results_data
    
    def get_search_suggestions(self):
        """获取搜索建议"""
        suggestions = self.find_elements(self.SEARCH_SUGGESTIONS)
        suggestion_texts = [sug.text for sug in suggestions if sug.text]
        
        self.logger.info(f"获取到 {len(suggestion_texts)} 个搜索建议")
        return suggestion_texts
    
    def open_settings(self):
        """打开搜索设置"""
        self.click(self.SETTINGS_MENU)
        self.wait_for_element_visible(self.SEARCH_SETTINGS)
        self.logger.info("打开搜索设置")
        return self
    
    def clear_search_history(self):
        """清除搜索历史"""
        # 这里可以实现清除搜索历史的逻辑
        self.logger.info("清除搜索历史")
        # 具体实现取决于百度页面的结构
    
    def get_page_title(self):
        """获取页面标题"""
        title = self.driver.title
        self.logger.debug(f"页面标题: {title}")
        return title
    
    def is_search_successful(self):
        """检查搜索是否成功"""
        try:
            results = self.get_search_results(1)
            return len(results) > 0
        except Exception:
            return False