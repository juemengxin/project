# core/models.py
from dataclasses import dataclass, asdict
from typing import Dict, Any, List, Optional
from datetime import datetime
import json

@dataclass
class TestResult:
    """测试结果数据模型"""
    test_id: str
    test_type: str
    status: str  # running, completed, failed
    tests_run: int = 0
    failures: int = 0
    errors: int = 0
    skipped: int = 0
    success: bool = False
    execution_time: float = 0.0
    timestamp: float = 0.0
    failure_details: List[Dict] = None
    error_details: List[Dict] = None
    config: Dict[str, Any] = None
    error_message: str = None
    
    def __post_init__(self):
        if self.failure_details is None:
            self.failure_details = []
        if self.error_details is None:
            self.error_details = []
        if self.config is None:
            self.config = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    def to_json(self) -> str:
        """转换为JSON字符串"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)

@dataclass
class TestCase:
    """测试用例数据模型"""
    name: str
    file: str
    description: str
    module: str
    class_name: str = None
    methods: List[str] = None
    
    def __post_init__(self):
        if self.methods is None:
            self.methods = []

@dataclass
class APITestCase:
    """API测试用例数据模型"""
    name: str
    url: str
    method: str
    headers: Dict[str, str]
    params: Dict[str, Any]
    data: Any = None
    expected_status: int = 200
    expected_response: Dict[str, Any] = None
    validation_rules: List[Dict] = None
    
    def __post_init__(self):
        if self.expected_response is None:
            self.expected_response = {}
        if self.validation_rules is None:
            self.validation_rules = []