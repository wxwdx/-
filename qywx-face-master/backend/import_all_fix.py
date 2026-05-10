#!/usr/bin/env python3
"""
批量导入class目录中所有中文名字的照片到数据库（修复版）
"""

import base64
import os
import traceback
from pathlib import Path
from typing import List, Dict, Tuple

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

def process_person(name: str, person_dir: Path) -> Dict:
    """处理一个人的所有照片"""
    results = {
        "name": name,
        "total_photos": 0,
        "success": 0,
        "failed": 0,
        "errors": []
    }
    
    try:
        # 遍历目录中的所有图片文件
        for img_file in person_dir.iterdir():
            if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
                results["total_photos"] += 1
                try:
                    # 转换为base64
                    img_b64 = image_to_base64(img_file)
                    
                    # 提取人脸特征向量
                    embedding = extract_single_face_embedding(img_b64)
                    
                    # 创建或获取person_id
                    person_id = get_or_create_person(username=name, name=name)
                    
                    # 添加人脸特征到数据库
                    face_id = add_face(person_id, embedding)
                    
                    results["success"] += 1
                    print(f"成功导入 {name}/{img_file.name}")
                    
                except Exception as e:
                    error_msg = f"{img_file.name}: {str(e)}"
                    results["errors"].append(error_msg)
                    results["failed"] += 1
                    print(f"失败导入 {name}/{img_file.name}: {str(e)}")
    except Exception as e:
        error_msg = f"处理目录失败: {str(e)}"
        results["errors"].append(error_msg)
        results["failed"] += 1
        print(f"处理目录 {name} 失败: {str(e)}")
    
    return results

def main():
    """主函数"""
    print("开始导入class目录中的照片到数据库...")
    
    # 初始化数据库
    try:
        init_db()
        print("数据库初始化完成")
    except Exception as e:
        print(f"数据库初始化失败: {str(e)}")
        return
    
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
    all_results = []
    for name, person_dir in person_dirs:
        print(f"\n处理 {name}...")
        result = process_person(name, person_dir)
        all_results.append(result)
    
    # 统计总结果
    total_persons = len(all_results)
    total_photos = sum(r["total_photos"] for r in all_results)
    total_success = sum(r["success"] for r in all_results)
    total_failed = sum(r["failed"] for r in all_results)
    
    print("\n====================================")
    print("导入完成！")
    print(f"总人数: {total_persons}")
    print(f"总照片数: {total_photos}")
    print(f"成功导入: {total_success}")
    print(f"失败导入: {total_failed}")
    print("====================================")
    
    # 打印失败的详细信息
    if total_failed > 0:
        print("\n失败详情:")
        for result in all_results:
            if result["failed"] > 0:
                print(f"\n{result['name']}:")
                for error in result["errors"]:
                    print(f"  - {error}")

if __name__ == "__main__":
    main()
