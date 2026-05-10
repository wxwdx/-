#!/usr/bin/env python3
"""
清空数据库中的所有人脸记录
"""

import sqlite3
from pathlib import Path

def clear_faces():
    """清空数据库中的所有人脸记录"""
    db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
    
    if not db_path.exists():
        print("数据库文件不存在")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 统计当前人脸数量
    cursor.execute("SELECT COUNT(*) FROM faces")
    current_count = cursor.fetchone()[0]
    print(f"当前数据库中的人脸数量: {current_count}")
    
    if current_count == 0:
        print("数据库中没有人脸记录，无需清空")
        conn.close()
        return
    
    # 确认操作
    confirm = input(f"确定要删除所有 {current_count} 条人脸记录吗？(y/n): ")
    if confirm.lower() != 'y':
        print("操作取消")
        conn.close()
        return
    
    # 删除所有人脸记录
    cursor.execute("DELETE FROM faces")
    conn.commit()
    
    # 验证删除结果
    cursor.execute("SELECT COUNT(*) FROM faces")
    new_count = cursor.fetchone()[0]
    print(f"\n删除完成！")
    print(f"删除前: {current_count} 条人脸记录")
    print(f"删除后: {new_count} 条人脸记录")
    
    # 统计用户数量
    cursor.execute("SELECT COUNT(*) FROM persons")
    user_count = cursor.fetchone()[0]
    print(f"\n用户记录保持不变: {user_count} 个用户")
    
    conn.close()

if __name__ == "__main__":
    clear_faces()
