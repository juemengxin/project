# test_cases/api/test_user_api.py
import unittest
from core.base_test import BaseTest

class TestUserAPI(BaseTest):
    def test_get_user(self):
        """测试获取用户信息"""
        response = self.api_client.get('/api/users/1')
        self.assert_response(response, 200)
        self.assertIn('id', response.json())
    
    def test_create_user(self):
        """测试创建用户"""
        data = {
            'name': '测试用户',
            'email': 'test@example.com'
        }
        response = self.api_client.post('/api/users', json=data)
        self.assert_response(response, 201)

if __name__ == '__main__':
    unittest.main()