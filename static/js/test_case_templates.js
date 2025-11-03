// 测试用例模板
const TEST_CASE_TEMPLATES = {
    web: `import unittest
from utils.drivers.web_driver import WebDriverManager
from utils.logger import setup_logger

class TestCustomWeb(unittest.TestCase):
    """自定义WEB测试用例"""
    
    def setUp(self):
        self.logger = setup_logger('test_custom_web')
        self.driver_manager = WebDriverManager()
        self.driver = self.driver_manager.get_driver(headless=True)
        
    def tearDown(self):
        self.driver_manager.quit_driver()
    
    def test_example(self):
        """示例测试用例"""
        self.logger.info("执行自定义WEB测试")
        self.driver.get("https://www.example.com")
        self.assertIn("Example", self.driver.title)
        self.logger.info("测试通过")
`,

    app: `import unittest
from utils.logger import setup_logger

class TestCustomApp(unittest.TestCase):
    """自定义APP测试用例"""
    
    def setUp(self):
        self.logger = setup_logger('test_custom_app')
        
    def test_example(self):
        """示例测试用例"""
        self.logger.info("执行自定义APP测试")
        # 这里添加APP测试逻辑
        self.assertTrue(True, "示例测试通过")
        self.logger.info("测试通过")
`,

    api: `import unittest
import requests
from utils.logger import setup_logger

class TestCustomAPI(unittest.TestCase):
    """自定义接口测试用例"""
    
    def setUp(self):
        self.logger = setup_logger('test_custom_api')
        self.base_url = "https://api.example.com"
        
    def test_example_api(self):
        """示例接口测试"""
        self.logger.info("执行自定义接口测试")
        
        # 测试GET请求
        response = requests.get(f"{self.base_url}/users")
        self.assertEqual(response.status_code, 200)
        
        # 验证响应数据
        data = response.json()
        self.assertIsInstance(data, list)
        
        self.logger.info("接口测试通过")
`
};

// 当测试类型改变时，自动填充模板代码
document.addEventListener('DOMContentLoaded', function() {
    const testTypeSelect = document.getElementById('testType');
    const testCodeTextarea = document.getElementById('testCode');
    
    if (testTypeSelect && testCodeTextarea) {
        testTypeSelect.addEventListener('change', function() {
            const selectedType = this.value;
            if (selectedType && TEST_CASE_TEMPLATES[selectedType]) {
                testCodeTextarea.value = TEST_CASE_TEMPLATES[selectedType];
            }
        });
    }
    
    // 同样为编辑模态框添加这个功能
    const editTestTypeSelect = document.getElementById('editTestType');
    const editTestCodeTextarea = document.getElementById('editTestCode');
    
    if (editTestTypeSelect && editTestCodeTextarea) {
        editTestTypeSelect.addEventListener('change', function() {
            const selectedType = this.value;
            if (selectedType && TEST_CASE_TEMPLATES[selectedType]) {
                editTestCodeTextarea.value = TEST_CASE_TEMPLATES[selectedType];
            }
        });
    }
});