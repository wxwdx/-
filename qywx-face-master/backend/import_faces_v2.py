#!/usr/bin/env python3
"""
导入class目录中所有中文名字的照片到数据库
确保正确识别人名，避免重复导入
"""

import base64
import sqlite3
from pathlib import Path
from typing import List, Tuple, Set

# 导入现有的模块
from db import get_or_create_person, add_face, init_db
from face_utils import extract_single_face_embedding

def get_class_dir() -> Path:
    """获取class目录路径"""
    return Path(r"C:\Users\ASUS\Desktop\微信小程序\class")

def is_chinese_name(name: str) -> bool:
    """判断是否为中文名字"""
    for char in name:
        if '\u4e00' <= char <= '\u9fa5':
            return True
    return False

def list_person_dirs(class_dir: Path) -> List[Tuple[str, Path]]:
    """列出class目录下的所有中文名字子目录"""
    person_dirs = []
    if not class_dir.exists():
        print(f"错误: class目录不存在: {class_dir}")
        return person_dirs
    
    for item in class_dir.iterdir():
        if item.is_dir() and is_chinese_name(item.name):
            person_dirs.append((item.name, item))
    
    print(f"发现 {len(person_dirs)} 个中文名字目录")
    for name, _ in person_dirs:
        print(f"  - {name}")
    
    return person_dirs

def image_to_base64(image_path: Path) -> str:
    """将图片转换为base64编码"""
    with open(image_path, 'rb') as f:
        image_data = f.read()
    return base64.b64encode(image_data).decode('utf-8')

def get_existing_faces(person_id: int) -> Set[str]:
    """获取数据库中已存在的图片文件名"""
    db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
    conn = sqlite3.connect(db_path)
    cursor = conn.execute(
        "SELECT image_name FROM faces WHERE person_id = ?",
        (person_id,)
    )
    existing = {row[0] for row in cursor.fetchall() if row[0]}
    conn.close()
    return existing

def import_person(name: str, person_dir: Path):
    """导入一个人的所有照片（通过文件名避免重复导入）"""
    print(f"\n导入 {name}...")
    
    # 创建或获取person_id
    person_id = get_or_create_person(username=name, name=name)
    print(f"  已创建/获取用户，person_id: {person_id}")
    
    # 获取已存在的图片文件名
    existing_files = get_existing_faces(person_id)
    if existing_files:
        print(f"  数据库中已存在 {len(existing_files)} 张图片")
    
    # 遍历目录中的所有图片文件
    success_count = 0
    failed_count = 0
    skipped_count = 0
    
    # 收集所有图片文件
    image_files = []
    for img_file in person_dir.iterdir():
        if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
            image_files.append(img_file)
    
    print(f"  目录中共有 {len(image_files)} 张图片")
    
    # 按文件名排序，确保导入顺序一致
    image_files.sort(key=lambda x: x.name)
    
    for img_file in image_files:
        # 检查数据库中是否已存在该文件名
        if img_file.name in existing_files:
            skipped_count += 1
            print(f"  跳过已存在的文件 {img_file.name}")
            continue
        
        try:
            # 转换为base64
            img_b64 = image_to_base64(img_file)
            
            # 提取人脸特征向量
            embedding = extract_single_face_embedding(img_b64)
            
            # 添加人脸特征到数据库，同时记录文件名
            db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
            conn = sqlite3.connect(db_path)
            cursor = conn.execute(
                "INSERT INTO faces (person_id, embedding, image_name) VALUES (?, ?, ?)",
                (person_id, ",".join(f"{x:.6f}" for x in embedding), img_file.name)
            )
            conn.commit()
            conn.close()
            
            success_count += 1
            print(f"  成功导入 {img_file.name}")
            
            # 每导入3张图片暂停一下，避免系统压力过大
            if success_count % 3 == 0:
                print(f"  已导入 {success_count} 张，暂停一下...")
                import time
                time.sleep(1)
            
        except Exception as e:
            failed_count += 1
            print(f"  失败导入 {img_file.name}: {str(e)}")
    
    print(f"  共导入 {success_count} 张图片，失败 {failed_count} 张，跳过 {skipped_count} 张")
    return success_count, failed_count

def main():
    """主函数"""
    print("开始导入class目录中的所有照片到数据库...")
    print("=" * 60)
    
    # 初始化数据库
    init_db()
    
    # 获取class目录
    class_dir = get_class_dir()
    
    # 列出所有中文名字目录
    person_dirs = list_person_dirs(class_dir)
    
    if not person_dirs:
        print("错误: class目录中没有找到中文名字的子目录")
        return
    
    # 导入每个目录的所有照片
    total_success = 0
    total_failed = 0
    total_skipped = 0
    
    for name, person_dir in person_dirs:
        success, failed = import_person(name, person_dir)
        total_success += success
        total_failed += failed
    
    print("\n" + "=" * 60)
    print("导入完成！")
    print(f"总成功导入: {total_success}")
    print(f"总失败导入: {total_failed}")
    print(f"总跳过导入: {total_skipped}")
    print("=" * 60)

if __name__ == "__main__":
    main()
