# services/api_service.py (无yaml版本)
import json
from typing import List, Dict, Any
from utils.logger import setup_logger
from core.exceptions import InvalidAPIDocument, APIParseError
from core.models import APITestCase

class APIService:
    """API服务类 - 无YAML版本"""
    
    def __init__(self):
        self.logger = setup_logger('api_service')
    
    def generate_test_cases(self, api_doc: Any) -> List[Dict[str, Any]]:
        """根据接口文档生成测试用例 - 仅支持JSON"""
        try:
            if isinstance(api_doc, str):
                # 只尝试解析JSON
                try:
                    api_data = json.loads(api_doc)
                except json.JSONDecodeError:
                    raise InvalidAPIDocument("只支持JSON格式的接口文档")
            else:
                api_data = api_doc
            
            test_cases = []
            
            # 根据不同的API文档格式解析
            if isinstance(api_data, dict):
                test_cases.extend(self._parse_custom_doc(api_data))
            elif isinstance(api_data, list):
                for api_item in api_data:
                    test_cases.extend(self._parse_custom_doc(api_item))
            else:
                raise InvalidAPIDocument("不支持的接口文档格式")
            
            self.logger.info(f"成功生成 {len(test_cases)} 个API测试用例")
            return [case.to_dict() for case in test_cases]
            
        except InvalidAPIDocument:
            raise
        except Exception as e:
            self.logger.error(f"解析接口文档失败: {str(e)}")
            raise APIParseError(f"解析接口文档失败: {str(e)}")
    
    def _parse_custom_doc(self, api_data: Dict[str, Any]) -> List[APITestCase]:
        """解析自定义格式的API文档"""
        test_cases = []
        
        # 生成正常测试用例
        normal_case = APITestCase(
            name=api_data.get('name', 'unknown_api'),
            url=api_data.get('url', ''),
            method=api_data.get('method', 'GET').upper(),
            headers=api_data.get('headers', {}),
            params=api_data.get('parameters', {}),
            data=api_data.get('body'),
            expected_status=api_data.get('expected_status', 200)
        )
        test_cases.append(normal_case)
        
        return test_cases