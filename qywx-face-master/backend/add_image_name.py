#!/usr/bin/env python3
"""
添加image_name字段到faces表
"""

import sqlite3
from pathlib import Path

def add_image_name_column():
    """添加image_name字段"""
    db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
    conn = sqlite3.connect(db_path)
    
    try:
        # 添加image_name字段
        conn.execute("ALTER TABLE faces ADD COLUMN image_name TEXT")
        conn.commit()
        print("成功添加image_name字段")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print("image_name字段已存在")
        else:
            print(f"添加字段失败: {e}")
    
    conn.close()

if __name__ == "__main__":
    add_image_name_column()
