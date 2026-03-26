#!/usr/bin/env python3
"""API Test Tool Error Handling Example"""

from api_test_tool import (
    RequestHandler, ConfigManager, DatabaseManager, 
    logger, APIError, ConfigError, DatabaseError, ErrorHandler
)

if __name__ == "__main__":
    print("===== API Test Tool Error Handling Example =====")
    
    # 1. 配置错误处理
    print("\n1. Config Error Handling")
    try:
        config = ConfigManager()
        # 尝试加载不存在的配置文件
        config.load_config("non_existent_config.yaml")
    except ConfigError as e:
        print(f"Caught ConfigError: {e.message}")
    except Exception as e:
        print(f"Caught unexpected error: {str(e)}")
    
    # 2. 数据库错误处理
    print("\n2. Database Error Handling")
    try:
        db = DatabaseManager()
        # 尝试连接不存在的数据库
        db.connect('sqlite', database='non_existent.db')
    except DatabaseError as e:
        print(f"Caught DatabaseError: {e.message}")
    except Exception as e:
        print(f"Caught unexpected error: {str(e)}")
    
    # 3. 通用错误处理
    print("\n3. General Error Handling")
    try:
        raise APIError("Test API error", status_code=500)
    except APIError as e:
        error_info = ErrorHandler.handle_error(e)
        print(f"Handled APIError: {error_info}")
    
    # 4. 日志示例
    print("\n4. Logging Example")
    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    logger.critical("This is a critical message")
    
    print("\nError handling example completed!")
