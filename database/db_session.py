# database/db_session.py
import sqlite3
import threading
from contextlib import contextmanager
from typing import Generator
from utils.logger import setup_logger

class DatabaseManager:
    """数据库管理器"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.logger = setup_logger('database_manager')
            self.connection_pool = {}
            self._initialized = True
    
    def get_connection(self, db_url: str = "sqlite:///test_platform.db") -> sqlite3.Connection:
        """获取数据库连接"""
        # 从SQLite URL中提取数据库文件路径
        if db_url.startswith('sqlite:///'):
            db_path = db_url[10:]  # 移除 'sqlite:///'
        else:
            db_path = 'test_platform.db'
        
        thread_id = threading.get_ident()
        connection_key = f"{db_path}_{thread_id}"
        
        if connection_key not in self.connection_pool:
            self.connection_pool[connection_key] = sqlite3.connect(
                db_path, check_same_thread=False
            )
            self.connection_pool[connection_key].row_factory = sqlite3.Row
        
        return self.connection_pool[connection_key]
    
    @contextmanager
    def get_cursor(self, db_url: str = "sqlite:///test_platform.db") -> Generator[sqlite3.Cursor, None, None]:
        """获取数据库游标的上下文管理器"""
        connection = self.get_connection(db_url)
        cursor = connection.cursor()
        try:
            yield cursor
            connection.commit()
        except Exception as e:
            connection.rollback()
            self.logger.error(f"数据库操作失败: {str(e)}")
            raise
        finally:
            cursor.close()
    
    def initialize_database(self):
        """初始化数据库表"""
        with self.get_cursor() as cursor:
            # 创建测试结果表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS test_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    test_id TEXT UNIQUE NOT NULL,
                    test_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    tests_run INTEGER DEFAULT 0,
                    failures INTEGER DEFAULT 0,
                    errors INTEGER DEFAULT 0,
                    skipped INTEGER DEFAULT 0,
                    success BOOLEAN DEFAULT FALSE,
                    execution_time REAL DEFAULT 0.0,
                    timestamp REAL NOT NULL,
                    failure_details TEXT,
                    error_details TEXT,
                    config TEXT,
                    error_message TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 创建测试用例表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS test_cases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    description TEXT,
                    test_type TEXT NOT NULL,
                    module TEXT NOT NULL,
                    class_name TEXT,
                    methods TEXT,
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            self.logger.info("数据库初始化完成")

# 全局数据库管理器实例
db_manager = DatabaseManager()