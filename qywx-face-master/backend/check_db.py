#!/usr/bin/env python3
"""
检查数据库中的人脸数据
"""

import sqlite3
from pathlib import Path

def check_database():
    """检查数据库中的数据"""
    db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    
    # 检查persons表
    print("=== 检查persons表 ===")
    cursor = conn.execute("SELECT id, student_id, username, name FROM persons")
    persons = cursor.fetchall()
    print(f"共 {len(persons)} 个用户")
    
    # 打印前10个用户
    for i, person in enumerate(persons[:10]):
        print(f"{i+1}. id: {person['id']}, student_id: {person['student_id']}, username: {person['username']}, name: {person['name']}")
    
    if len(persons) > 10:
        print("... 还有更多用户")
    
    # 检查faces表
    print("\n=== 检查faces表 ===")
    cursor = conn.execute("SELECT COUNT(*) as count FROM faces")
    faces_count = cursor.fetchone()["count"]
    print(f"共 {faces_count} 个人脸特征")
    
    # 检查每个人的人脸数量
    print("\n=== 每个人的人脸数量 ===")
    cursor = conn.execute("""
        SELECT p.name, COUNT(f.id) as face_count
        FROM persons p
        LEFT JOIN faces f ON p.id = f.person_id
        GROUP BY p.id
        ORDER BY face_count DESC
    """)
    face_counts = cursor.fetchall()
    
    for i, row in enumerate(face_counts[:10]):
        print(f"{i+1}. {row['name']}: {row['face_count']} 张人脸")
    
    if len(face_counts) > 10:
        print("... 还有更多用户")
    
    conn.close()

if __name__ == "__main__":
    check_database()
