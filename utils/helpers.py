import uuid
import time
import json
import hashlib
from datetime import datetime
from typing import Any, Dict

def generate_test_id() -> str:
    """生成测试ID"""
    return f"test_{int(time.time())}_{uuid.uuid4().hex[:8]}"

def format_timestamp(timestamp: float) -> str:
    """格式化时间戳"""
    return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')

def calculate_md5(data: str) -> str:
    """计算MD5哈希"""
    return hashlib.md5(data.encode('utf-8')).hexdigest()

def safe_json_loads(data: str, default: Any = None) -> Any:
    """安全的JSON解析"""
    try:
        return json.loads(data)
    except (json.JSONDecodeError, TypeError):
        return default

def validate_email(email: str) -> bool:
    """验证邮箱格式"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def retry_on_exception(max_retries: int = 3, delay: float = 1.0, exceptions: tuple = (Exception,)):
    """重试装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == max_retries - 1:
                        raise e
                    time.sleep(delay)
            return None
        return wrapper
    return decorator

class TestResultStorage:
    """测试结果存储（简化版，生产环境建议使用数据库）"""
    
    _storage = {}
    
    @classmethod
    def store(cls, test_id: str, result: Dict[str, Any]):
        """存储测试结果"""
        cls._storage[test_id] = result
    
    @classmethod
    def get(cls, test_id: str) -> Dict[str, Any]:
        """获取测试结果"""
        return cls._storage.get(test_id)
    
    @classmethod
    def cleanup_old_results(cls, max_age_hours: int = 24):
        """清理旧结果"""
        current_time = time.time()
        expired_keys = []
        
        for test_id, result in cls._storage.items():
            timestamp = result.get('timestamp', 0)
            if current_time - timestamp > max_age_hours * 3600:
                expired_keys.append(test_id)
        
        for key in expired_keys:
            del cls._storage[key]