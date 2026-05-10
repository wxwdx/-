#!/usr/bin/env python3
"""
清理数据库并重新导入class目录中的照片
"""

import base64
import sqlite3
from pathlib import Path
from typing import List, Tuple

# 导入现有的模块
from db import get_or_create_person, add_face, init_db
from face_utils import extract_single_face_embedding

def get_class_dir() -> Path:
    """获取class目录路径"""
    return Path(r"C:\Users\ASUS\Desktop\微信小程序\class")

def list_person_dirs(class_dir: Path) -> List[Tuple[str, Path]]:
    """列出class目录下的所有中文名字子目录"""
    person_dirs = []
    for item in class_dir.iterdir():
        if item.is_dir() and any('\u4e00' <= c <= '\u9fff' for c in item.name):
            person_dirs.append((item.name, item))
    return person_dirs

def image_to_base64(image_path: Path) -> str:
    """将图片转换为base64编码"""
    with open(image_path, 'rb') as f:
        image_data = f.read()
    return base64.b64encode(image_data).decode('utf-8')

def clean_database():
    """清空数据库中的数据"""
    db_path = Path(__file__).resolve().parent / "face_db.sqlite3"
    conn = sqlite3.connect(db_path)
    
    # 删除所有数据
    conn.execute("DELETE FROM faces")
    conn.execute("DELETE FROM persons")
    conn.execute("VACUUM")  # 压缩数据库
    
    conn.commit()
    conn.close()
    print("数据库已清空")

def import_all_photos():
    """导入所有照片"""
    print("开始导入class目录中的照片到数据库...")
    
    # 初始化数据库
    init_db()
    print("数据库初始化完成")
    
    # 获取class目录
    class_dir = get_class_dir()
    print(f"class目录路径: {class_dir}")
    
    if not class_dir.exists():
        print(f"错误: class目录不存在 - {class_dir}")
        return
    
    # 列出所有中文名字的子目录
    person_dirs = list_person_dirs(class_dir)
    print(f"找到 {len(person_dirs)} 个中文名字的子目录")
    
    # 打印找到的子目录
    for name, _ in person_dirs:
        print(f"  - {name}")
    
    if not person_dirs:
        print("错误: class目录中没有找到中文名字的子目录")
        return
    
    # 处理每个子目录
    total_success = 0
    total_failed = 0
    
    for name, person_dir in person_dirs:
        print(f"\n处理 {name}...")
        
        # 创建或获取person_id
        person_id = get_or_create_person(username=name, name=name)
        print(f"  已创建/获取用户，person_id: {person_id}")
        
        # 遍历目录中的图片文件
        success_count = 0
        failed_count = 0
        
        for img_file in person_dir.iterdir():
            if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
                try:
                    # 转换为base64
                    img_b64 = image_to_base64(img_file)
                    
                    # 提取人脸特征向量
                    embedding = extract_single_face_embedding(img_b64)
                    
                    # 添加人脸特征到数据库
                    face_id = add_face(person_id, embedding)
                    
                    success_count += 1
                    print(f"  成功导入 {img_file.name}")
                    
                except Exception as e:
                    failed_count += 1
                    print(f"  失败导入 {img_file.name}: {str(e)}")
        
        total_success += success_count
        total_failed += failed_count
        print(f"  共导入 {success_count} 张图片，失败 {failed_count} 张")
    
    print("\n====================================")
    print("导入完成！")
    print(f"总成功导入: {total_success}")
    print(f"总失败导入: {total_failed}")
    print("====================================")

def main():
    """主函数"""
    print("开始清理和重新导入数据...")
    
    # 清理数据库
    clean_database()
    
    # 重新导入所有照片
    import_all_photos()

if __name__ == "__main__":
    main()
