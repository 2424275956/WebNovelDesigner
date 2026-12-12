import sys
from contextlib import closing
from pathlib import Path

from utils.paths import user_data_path

try:
    import pysqlite3
    sys.modules['sqlite3'] = pysqlite3
except ImportError:
    pass
import sqlite3

class SqliteDB:

    # 获取SQLite连接
    @classmethod  # 使用类方法装饰器，表示这是一个类方法，可以通过类名直接调用
    def get_conn(cls, db_path=user_data_path("resources/db/app.db")):  # 定义一个获取数据库连接的类方法，默认数据库路径为"resources/db/app.db"
        # 未连接数据库时执行  # 单行注释：当数据库连接对象为None时，即未连接数据库时执行以下代码
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)  # 创建数据库文件所需的目录结构，如果已存在则不创建
        _conn = sqlite3.connect(db_path, timeout=10.0)  # 连接数据库，设置超时时间为10秒
        _conn.row_factory = sqlite3.Row
        return _conn

    # 执行SQLite语句
    @classmethod
    def execute(cls, sql, params=None):
        with cls.get_conn() as conn:
            with closing(conn.cursor()) as cursor:
                if params:
                    cursor.execute(sql, params)
                else:
                    cursor.execute(sql)
                conn.commit()
                return cursor.lastrowid

    # 执行SQLite语句
    @classmethod
    def query_execute(cls, sql, params=None):
        with cls.get_conn() as conn:
            with closing(conn.cursor()) as cursor:
                if params:
                    cursor.execute(sql, params)
                else:
                    cursor.execute(sql)
                return cursor.fetchone()

            # 执行SQLite语句
    @classmethod
    def execute_batch(cls, sql, params=None):
        with cls.get_conn() as conn:
            with closing(conn.cursor()) as cursor:
                if params:
                    cursor.executemany(sql, params)
                else:
                    cursor.executemany(sql)
                conn.commit()

    # 执行SQLite语句
    @classmethod
    def query_execute_batch(cls, sql, params=None):
        with cls.get_conn() as conn:
            with closing(conn.cursor()) as cursor:
                if params:
                    cursor.execute(sql, params)
                else:
                    cursor.execute(sql)
                return cursor.fetchall()