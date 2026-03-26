import sqlite3
from typing import Dict, Any, Optional, List
from api_test_tool.core.logger import logger
from api_test_tool.core.error_handling import DatabaseError

# 延迟导入，避免依赖问题
try:
    import mysql.connector
except ImportError:
    mysql = None
else:
    mysql = mysql.connector

try:
    import psycopg2
except ImportError:
    psycopg2 = None

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.cursor = None
    
    def connect(self, db_type: str, **kwargs) -> bool:
        """连接数据库
        
        Args:
            db_type: 数据库类型，支持 'sqlite', 'mysql', 'postgres'
            **kwargs: 连接参数
                - sqlite: database
                - mysql: host, port, user, password, database
                - postgres: host, port, user, password, dbname
            
        Returns:
            是否连接成功
        """
        try:
            if db_type == 'sqlite':
                database = kwargs.get('database')
                self.connection = sqlite3.connect(database)
                self.cursor = self.connection.cursor()
            
            elif db_type == 'mysql':
                if mysql is None:
                    error_msg = "mysql-connector-python is not installed"
                    logger.error(error_msg)
                    raise DatabaseError(error_msg)
                    return False
                self.connection = mysql.connect(
                    host=kwargs.get('host'),
                    port=kwargs.get('port', 3306),
                    user=kwargs.get('user'),
                    password=kwargs.get('password'),
                    database=kwargs.get('database')
                )
                self.cursor = self.connection.cursor(dictionary=True)
            
            elif db_type == 'postgres':
                if psycopg2 is None:
                    error_msg = "psycopg2-binary is not installed"
                    logger.error(error_msg)
                    raise DatabaseError(error_msg)
                    return False
                self.connection = psycopg2.connect(
                    host=kwargs.get('host'),
                    port=kwargs.get('port', 5432),
                    user=kwargs.get('user'),
                    password=kwargs.get('password'),
                    dbname=kwargs.get('dbname')
                )
                self.cursor = self.connection.cursor()
            
            else:
                error_msg = f"Unsupported database type: {db_type}"
                logger.error(error_msg)
                return False
            
            logger.info(f"Connected to {db_type} database")
            return True
        
        except Exception as e:
            error_msg = f"Failed to connect to database: {str(e)}"
            logger.error(error_msg)
            raise DatabaseError(error_msg)
            return False
    
    def execute(self, query: str, params: tuple = None) -> bool:
        """执行SQL语句
        
        Args:
            query: SQL语句
            params: 参数
            
        Returns:
            是否执行成功
        """
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            
            if self.connection:
                self.connection.commit()
            
            logger.debug(f"Executed query: {query}")
            return True
        except Exception as e:
            error_msg = f"Failed to execute query: {str(e)}"
            logger.error(error_msg)
            raise DatabaseError(error_msg)
            return False
    
    def fetch_all(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """执行查询并返回所有结果
        
        Args:
            query: SQL查询语句
            params: 参数
            
        Returns:
            查询结果列表
        """
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            
            results = self.cursor.fetchall()
            
            # 处理不同数据库的结果格式
            if hasattr(self.cursor, 'description') and self.cursor.description:
                columns = [desc[0] for desc in self.cursor.description]
                result_list = [dict(zip(columns, row)) for row in results]
            else:
                result_list = results
            
            logger.debug(f"Fetched {len(result_list)} results for query: {query}")
            return result_list
        except Exception as e:
            error_msg = f"Failed to fetch results: {str(e)}"
            logger.error(error_msg)
            raise DatabaseError(error_msg)
            return []
    
    def fetch_one(self, query: str, params: tuple = None) -> Optional[Dict[str, Any]]:
        """执行查询并返回第一条结果
        
        Args:
            query: SQL查询语句
            params: 参数
            
        Returns:
            查询结果
        """
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            
            result = self.cursor.fetchone()
            
            # 处理不同数据库的结果格式
            if result and hasattr(self.cursor, 'description') and self.cursor.description:
                columns = [desc[0] for desc in self.cursor.description]
                formatted_result = dict(zip(columns, result))
            else:
                formatted_result = result
            
            logger.debug(f"Fetched single result for query: {query}")
            return formatted_result
        except Exception as e:
            error_msg = f"Failed to fetch result: {str(e)}"
            logger.error(error_msg)
            raise DatabaseError(error_msg)
            return None
    
    def close(self):
        """关闭数据库连接"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.connection:
                self.connection.close()
            logger.info("Database connection closed")
        except Exception as e:
            error_msg = f"Failed to close database connection: {str(e)}"
            logger.error(error_msg)
            raise DatabaseError(error_msg)
    
    def get_table_schema(self, table_name: str) -> List[Dict[str, Any]]:
        """获取表结构
        
        Args:
            table_name: 表名
            
        Returns:
            表结构信息
        """
        try:
            if self.connection:
                if hasattr(self.connection, 'dialect') and self.connection.dialect == 'sqlite':
                    query = f"PRAGMA table_info({table_name})"
                elif hasattr(self.connection, 'database') and 'mysql' in str(self.connection):
                    query = f"DESCRIBE {table_name}"
                elif hasattr(self.connection, 'dsn') and 'postgres' in str(self.connection):
                    query = fr"\d {table_name}"
                else:
                    logger.warning(f"Unsupported database type for schema retrieval")
                    return []
                
                schema = self.fetch_all(query)
                logger.debug(f"Retrieved schema for table: {table_name}")
                return schema
            logger.warning("No database connection established")
            return []
        except Exception as e:
            error_msg = f"Failed to get table schema: {str(e)}"
            logger.error(error_msg)
            raise DatabaseError(error_msg)
            return []
