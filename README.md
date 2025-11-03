test_platform/
├── app.py                      # Flask主应用
├── config.py                   # 配置文件
├── requirements.txt
├── .env.example
├── README.md
├── templates/                  # HTML模板
│   ├── base.html
│   ├── index.html
│   ├── web_test.html
│   ├── app_test.html
│   ├── api_test.html
│   └── report.html
├── static/
│   ├── css/
│   ├── js/
│   └── images/
├── core/                       # 核心模块
│   ├── __init__.py
│   ├── models.py               # 数据模型
│   └── exceptions.py           # 自定义异常
├── services/                   # 业务逻辑层
│   ├── __init__.py
│   ├── test_service.py
│   ├── report_service.py
│   └── api_service.py
├── test_cases/                 # 测试用例
│   ├── web/
│   │   ├── pages/              # 页面对象
│   │   │   ├── base_page.py
│   │   │   └── baidu_page.py
│   │   └── tests/              # 测试用例
│   │       └── test_baidu.py
│   ├── app/
│   │   ├── pages/
│   │   │   ├── base_page.py
│   │   │   └── baidu_app.py
│   │   └── tests/
│   │       └── test_baidu_app.py
│   └── api/
│       └── test_api.py
├── utils/                      # 工具类
│   ├── __init__.py
│   ├── drivers/                # 驱动管理
│   │   ├── web_driver.py
│   │   └── app_driver.py
│   ├── parser/
│   │   ├── api_parser.py
│   │   └── swagger_parser.py
│   ├── logger.py
│   ├── report_generator.py
│   └── helpers.py
├── database/                   # 数据库相关
│   ├── __init__.py
│   └── db_session.py
├── logs/                       # 日志文件
├── reports/                    # 测试报告
├── screenshots/                # 截图文件
└── uploads/                    # 文件上传# project
