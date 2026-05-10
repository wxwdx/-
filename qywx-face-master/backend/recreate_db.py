#!/usr/bin/env python3
"""
删除并重新创建数据库文件
"""

import os
from pathlib import Path

# 导入现有的模块
from db import init_db

def recreate_database():
    """删除并重新创建数据库文件"""
    db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
    print(f"数据库路径: {db_path}")
    print(f"数据库是否存在: {db_path.exists()}")
    
    if db_path.exists():
        try:
            os.remove(db_path)
            print("数据库文件已删除")
        except Exception as e:
            print(f"删除数据库文件失败: {str(e)}")
            return
    
    # 重新创建数据库
    try:
        init_db()
        print("数据库已重新创建")
    except Exception as e:
        print(f"重新创建数据库失败: {str(e)}")

if __name__ == "__main__":
    print("开始重建数据库...")
    recreate_database()
