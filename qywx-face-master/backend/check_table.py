#!/usr/bin/env python3
"""
检查数据库表结构
"""

import sqlite3
from pathlib import Path

def check_table():
    """检查faces表的列"""
    db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
    conn = sqlite3.connect(db_path)
    
    # 获取faces表的列信息
    cursor = conn.execute("PRAGMA table_info(faces)")
    columns = cursor.fetchall()
    
    print("faces表的列:")
    for col in columns:
        print(f"  {col[1]} ({col[2]})")
    
    conn.close()

if __name__ == "__main__":
    check_table()
