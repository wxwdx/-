#!/usr/bin/env python3
"""
检查数据库中是否存在重复的人脸数据
"""

import sqlite3
from pathlib import Path

def check_duplicates():
    """检查数据库中的重复数据"""
    db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    
    # 检查付昌劼的人脸数量
    print("=== 检查付昌劼的人脸数据 ===")
    cursor = conn.execute("""
        SELECT p.id as person_id, p.name, COUNT(f.id) as face_count
        FROM persons p
        JOIN faces f ON p.id = f.person_id
        WHERE p.name = '付昌劼'
        GROUP BY p.id
    """)
    result = cursor.fetchone()
    if result:
        print(f"付昌劼的person_id: {result['person_id']}")
        print(f"数据库中的人脸数量: {result['face_count']}")
    
    # 查看付昌劼的具体人脸数据
    print("\n=== 付昌劼的人脸数据详情 ===")
    cursor = conn.execute("""
        SELECT f.id, f.created_at
        FROM faces f
        JOIN persons p ON f.person_id = p.id
        WHERE p.name = '付昌劼'
        ORDER BY f.created_at DESC
        LIMIT 10
    """)
    rows = cursor.fetchall()
    print(f"最近10条人脸数据:")
    for row in rows:
        print(f"  id: {row['id']}, created_at: {row['created_at']}")
    
    # 检查所有用户的人脸数据
    print("\n=== 所有用户的人脸数据 ===")
    cursor = conn.execute("""
        SELECT p.name, COUNT(f.id) as face_count
        FROM persons p
        LEFT JOIN faces f ON p.id = f.person_id
        GROUP BY p.id
        ORDER BY face_count DESC
    """)
    rows = cursor.fetchall()
    for row in rows:
        print(f"{row['name']}: {row['face_count']} 张人脸")
    
    conn.close()

if __name__ == "__main__":
    check_duplicates()
