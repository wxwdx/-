#!/usr/bin/env python3
"""
详细测试导入脚本的执行情况
"""

import base64
import os
from pathlib import Path
from typing import List, Dict, Tuple

# 导入现有的模块
from db import get_or_create_person, add_face, init_db
from face_utils import extract_single_face_embedding, decode_base64_image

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

def test_import():
    """测试导入功能"""
    print("开始测试导入功能...")
    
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
    for name, _ in person_dirs[:5]:  # 只打印前5个
        print(f"  - {name}")
    
    if len(person_dirs) > 5:
        print(f"  ... 还有 {len(person_dirs) - 5} 个目录")
    
    # 测试处理一个人的照片
    if person_dirs:
        name, person_dir = person_dirs[0]
        print(f"\n测试处理 {name}...")
        
        # 查找第一张图片
        img_files = []
        for img_file in person_dir.iterdir():
            if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
                img_files.append(img_file)
                break
        
        if img_files:
            img_file = img_files[0]
            print(f"测试处理图片: {img_file.name}")
            
            try:
                # 转换为base64
                img_b64 = image_to_base64(img_file)
                print(f"图片转换成功，大小: {len(img_b64)} 字符")
                
                # 提取人脸特征向量
                embedding = extract_single_face_embedding(img_b64)
                print(f"人脸特征提取成功，维度: {len(embedding)}")
                
                # 创建或获取person_id
                person_id = get_or_create_person(username=name, name=name)
                print(f"创建/获取用户成功，person_id: {person_id}")
                
                # 添加人脸特征到数据库
                face_id = add_face(person_id, embedding)
                print(f"添加人脸特征成功，face_id: {face_id}")
                
            except Exception as e:
                print(f"处理失败: {str(e)}")
        else:
            print("该目录下没有图片文件")

if __name__ == "__main__":
    test_import()
