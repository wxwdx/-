#!/usr/bin/env python3
"""
检查数据库中人脸照片的分配情况，确认是否有照片被错误分配给其他用户
"""

import sqlite3
from pathlib import Path
from collections import defaultdict

def check_face_assignments():
    """检查数据库中人脸照片的分配情况"""
    db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
    
    if not db_path.exists():
        print("数据库文件不存在")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 获取所有用户信息
    cursor.execute("SELECT id, name FROM persons")
    users = {row[0]: row[1] for row in cursor.fetchall()}
    
    # 获取所有人脸记录，包含用户ID和图片名称
    cursor.execute("SELECT person_id, image_name FROM faces WHERE image_name IS NOT NULL")
    face_records = cursor.fetchall()
    
    conn.close()
    
    print("开始检查人脸照片分配情况...")
    print("=" * 60)
    
    # 分析每个用户的照片
    user_photos = defaultdict(list)
    for person_id, image_name in face_records:
        if person_id in users:
            user_photos[users[person_id]].append(image_name)
    
    # 检查异常情况
    potential_issues = []
    
    for user_name, photos in user_photos.items():
        print(f"\n用户: {user_name} (共 {len(photos)} 张照片)")
        
        # 检查照片命名模式
        prefixes = set()
        for photo in photos:
            # 提取照片文件名的前缀（通常是拼音或姓名首字母）
            if '_' in photo:
                prefix = photo.split('_')[0].lower()
                prefixes.add(prefix)
        
        if prefixes:
            print(f"  照片前缀: {sorted(prefixes)}")
            
            # 如果有多个前缀，可能存在问题
            if len(prefixes) > 1:
                potential_issues.append({
                    'user': user_name,
                    'issue': f'存在多个照片前缀: {sorted(prefixes)}',
                    'photos': photos
                })
        
        # 显示前5张照片作为示例
        sample_photos = photos[:5]
        if sample_photos:
            print(f"  示例照片: {sample_photos}")
    
    print("\n" + "=" * 60)
    
    if potential_issues:
        print("发现潜在问题:")
        print("-" * 60)
        for issue in potential_issues:
            print(f"用户: {issue['user']}")
            print(f"问题: {issue['issue']}")
            print(f"示例照片: {issue['photos'][:3]}")
            print()
    else:
        print("未发现明显的照片分配问题")
    
    # 统计总数据
    print("\n统计信息:")
    print(f"总用户数: {len(users)}")
    print(f"总照片数: {len(face_records)}")
    print(f"平均每人照片数: {len(face_records) / len(users):.1f}")

if __name__ == "__main__":
    check_face_assignments()
