#!/usr/bin/env python3
"""
清理数据库中的数据
"""

import sqlite3
from pathlib import Path

def clean_database():
    """清空数据库中的数据"""
    db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
    print(f"数据库路径: {db_path}")
    print(f"数据库是否存在: {db_path.exists()}")
    
    if not db_path.exists():
        print("错误: 数据库文件不存在")
        return
    
    conn = sqlite3.connect(db_path)
    print("数据库连接成功")
    
    try:
        # 删除所有数据
        conn.execute("DELETE FROM faces")
        print("已删除faces表中的数据")
        
        conn.execute("DELETE FROM persons")
        print("已删除persons表中的数据")
        
        conn.execute("VACUUM")  # 压缩数据库
        print("已压缩数据库")
        
        conn.commit()
        print("数据库已清空")
    except Exception as e:
        print(f"清理数据库失败: {str(e)}")
        conn.rollback()
    finally:
        conn.close()
        print("数据库连接已关闭")

if __name__ == "__main__":
    print("开始清理数据库...")
    clean_database()
