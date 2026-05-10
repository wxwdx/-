#!/usr/bin/env python3
"""
统计数据库中人脸记录的数量
"""

import sqlite3
from pathlib import Path

def count_faces():
    """统计数据库中人脸记录的数量"""
    db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
    
    if not db_path.exists():
        print("数据库文件不存在")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 统计总人脸数量
    cursor.execute("SELECT COUNT(*) FROM faces")
    total_faces = cursor.fetchone()[0]
    print(f"数据库中总人脸数量: {total_faces}")
    
    # 按用户统计人脸数量
    cursor.execute("""
        SELECT p.name, COUNT(f.id) as face_count
        FROM persons p
        LEFT JOIN faces f ON p.id = f.person_id
        GROUP BY p.id
        ORDER BY face_count DESC
    """)
    
    print("\n各用户人脸数量:")
    print("-" * 40)
    print(f"{'用户名':<15} {'人脸数量':<10}")
    print("-" * 40)
    
    for row in cursor.fetchall():
        name, count = row
        print(f"{name:<15} {count:<10}")
    
    conn.close()

if __name__ == "__main__":
    count_faces()
