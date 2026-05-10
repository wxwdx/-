#!/usr/bin/env python3
"""
检查并处理数据库中重复的用户记录
"""

import sqlite3
from pathlib import Path

def check_duplicate_users():
    """检查数据库中重复的用户记录"""
    db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
    
    if not db_path.exists():
        print("数据库文件不存在")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 检查重复的用户名
    cursor.execute("""
        SELECT name, COUNT(*) as count
        FROM persons
        GROUP BY name
        HAVING count > 1
    """)
    
    duplicate_users = cursor.fetchall()
    
    if not duplicate_users:
        print("没有发现重复的用户")
        conn.close()
        return
    
    print("发现重复的用户:")
    print("-" * 40)
    print(f"{'用户名':<15} {'重复次数':<10}")
    print("-" * 40)
    
    for name, count in duplicate_users:
        print(f"{name:<15} {count:<10}")
    
    # 查看具体的重复用户记录
    for name, _ in duplicate_users:
        print(f"\n{name} 的所有记录:")
        print("-" * 40)
        print(f"{'ID':<5} {'用户名':<15} {'学生ID':<10}")
        print("-" * 40)
        
        cursor.execute("SELECT id, name, student_id FROM persons WHERE name = ?", (name,))
        for row in cursor.fetchall():
            user_id, user_name, student_id = row
            student_id_str = student_id if student_id else "-"
            print(f"{user_id:<5} {user_name:<15} {student_id_str:<10}")
    
    conn.close()

def merge_duplicate_users():
    """合并重复的用户记录"""
    db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
    
    if not db_path.exists():
        print("数据库文件不存在")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 检查重复的用户名
    cursor.execute("""
        SELECT name, COUNT(*) as count
        FROM persons
        GROUP BY name
        HAVING count > 1
    """)
    
    duplicate_users = cursor.fetchall()
    
    if not duplicate_users:
        print("没有发现重复的用户")
        conn.close()
        return
    
    print("开始合并重复的用户记录...")
    
    for name, _ in duplicate_users:
        # 获取该用户名的所有用户ID，按ID排序
        cursor.execute("SELECT id FROM persons WHERE name = ? ORDER BY id", (name,))
        user_ids = [row[0] for row in cursor.fetchall()]
        
        # 保留第一个用户ID，将其他用户的人脸数据合并到第一个用户
        main_user_id = user_ids[0]
        duplicate_ids = user_ids[1:]
        
        print(f"\n合并 {name} 的用户记录:")
        print(f"  主用户ID: {main_user_id}")
        print(f"  重复用户ID: {duplicate_ids}")
        
        # 统计需要移动的人脸记录
        for duplicate_id in duplicate_ids:
            cursor.execute("SELECT COUNT(*) FROM faces WHERE person_id = ?", (duplicate_id,))
            face_count = cursor.fetchone()[0]
            print(f"  从用户ID {duplicate_id} 移动 {face_count} 张人脸到主用户")
            
            # 移动人脸记录
            cursor.execute("UPDATE faces SET person_id = ? WHERE person_id = ?", (main_user_id, duplicate_id))
            
            # 删除重复的用户记录
            cursor.execute("DELETE FROM persons WHERE id = ?", (duplicate_id,))
        
    conn.commit()
    conn.close()
    print("\n合并完成！")

if __name__ == "__main__":
    print("检查重复用户...")
    check_duplicate_users()
    
    print("\n" + "="*50)
    print("合并重复用户...")
    merge_duplicate_users()
    
    print("\n" + "="*50)
    print("合并后的用户情况:")
    # 重新运行统计
    import count_faces
    count_faces.count_faces()
