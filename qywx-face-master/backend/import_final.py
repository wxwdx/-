#!/usr/bin/env python3
"""
导入class目录中最后剩余的中文名字照片到数据库
"""

import base64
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

def import_person(name: str, person_dir: Path, max_images: int = 3):
    """导入一个人的照片（最多max_images张）"""
    print(f"导入 {name}...")
    
    # 创建或获取person_id
    person_id = get_or_create_person(username=name, name=name)
    print(f"  已创建/获取用户，person_id: {person_id}")
    
    # 遍历目录中的图片文件
    count = 0
    for img_file in person_dir.iterdir():
        if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
            try:
                # 转换为base64
                img_b64 = image_to_base64(img_file)
                
                # 提取人脸特征向量
                embedding = extract_single_face_embedding(img_b64)
                
                # 添加人脸特征到数据库
                face_id = add_face(person_id, embedding)
                
                count += 1
                print(f"  成功导入 {img_file.name}")
                
                if count >= max_images:
                    break
            except Exception as e:
                print(f"  失败导入 {img_file.name}: {str(e)}")
    
    print(f"  共导入 {count} 张图片")

def main():
    """主函数"""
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
    
    # 跳过前10个目录，导入剩余的
    remaining_dirs = person_dirs[10:]
    print(f"\n处理剩余 {len(remaining_dirs)} 个目录:")
    for name, _ in remaining_dirs:
        print(f"  - {name}")
    
    # 导入每个目录的照片
    for name, person_dir in remaining_dirs:
        import_person(name, person_dir, max_images=3)  # 每个目录只导入3张图片
    
    print("\n导入完成！")

if __name__ == "__main__":
    main()
