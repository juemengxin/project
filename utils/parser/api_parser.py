import json
import yaml
from utils.logger import setup_logger

class APIParser:
    """接口文档解析器"""
    
    def __init__(self):
        self.logger = setup_logger('api_parser')
    
    def parse_from_json(self, api_doc):
        """从JSON解析接口文档生成测试用例"""
        try:
            if isinstance(api_doc, str):
                api_data = json.loads(api_doc)
            else:
                api_data = api_doc
            
            test_cases = []
            
            for api_name, api_info in api_data.items():
                # 生成正常流程测试用例
                normal_case = self._generate_normal_case(api_name, api_info)
                test_cases.append(normal_case)
                
                # 生成异常流程测试用例
                error_cases = self._generate_error_cases(api_name, api_info)
                test_cases.extend(error_cases)
            
            self.logger.info(f"成功生成 {len(test_cases)} 个测试用例")
            return test_cases
            
        except Exception as e:
            self.logger.error(f"解析接口文档失败: {str(e)}")
            raise
    
    def _generate_normal_case(self, api_name, api_info):
        """生成正常流程测试用例"""
        case = {
            'name': f'{api_name}_正常流程测试',
            'api_url': api_info.get('url', ''),
            'method': api_info.get('method', 'GET').upper(),
            'headers': api_info.get('headers', {}),
            'params': api_info.get('params', {}),
            'expected_status': api_info.get('expected_status', 200),
            'expected_response': api_info.get('expected_response', {}),
            'type': 'normal'
        }
        return case
    
    def _generate_error_cases(self, api_name, api_info):
        """生成异常流程测试用例"""
        error_cases = []
        
        # 参数缺失测试用例
        params = api_info.get('params', {})
        if params:
            for param_name in params.keys():
                error_case = {
                    'name': f'{api_name}_缺失参数_{param_name}',
                    'api_url': api_info.get('url', ''),
                    'method': api_info.get('method', 'GET').upper(),
                    'headers': api_info.get('headers', {}),
                    'params': {k: v for k, v in params.items() if k != param_name},
                    'expected_status': 400,
                    'expected_response': {'error': '参数缺失'},
                    'type': 'error'
                }
                error_cases.append(error_case)
        
        return error_cases
    
    def parse_from_yaml(self, yaml_content):
        """从YAML解析接口文档"""
        try:
            api_data = yaml.safe_load(yaml_content)
            return self.parse_from_json(api_data)
        except Exception as e:
            self.logger.error(f"解析YAML接口文档失败: {str(e)}")
            raise