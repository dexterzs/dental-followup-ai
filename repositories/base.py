import sqlite3
import os

# 数据库文件路径（项目根目录/data/clinic.db）
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(PROJECT_ROOT, "data", "clinic.db")


def get_connection():
    """获取数据库连接，Row factory 返回字典式行"""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def fetch_all(sql, params=()):
    """执行查询并返回字典列表"""
    conn = get_connection()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def fetch_one(sql, params=()):
    """执行查询并返回单行字典，无结果返回 None"""
    conn = get_connection()
    row = conn.execute(sql, params).fetchone()
    conn.close()
    return dict(row) if row else None


def execute(sql, params=()):
    """执行写操作并返回 lastrowid"""
    conn = get_connection()
    cursor = conn.execute(sql, params)
    conn.commit()
    last_id = cursor.lastrowid
    conn.close()
    return last_id


def execute_many(sql, params_list):
    """批量执行写操作"""
    conn = get_connection()
    conn.executemany(sql, params_list)
    conn.commit()
    conn.close()
