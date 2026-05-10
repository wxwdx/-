#!/usr/bin/env python3
"""
批量导入class目录中中文名字的照片到数据库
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
    # 硬编码class目录的绝对路径，使用原始字符串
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
    
    return results

def main():
    """主函数"""
    # 打开日志文件
    log_file = open("import_log.txt", "w", encoding="utf-8")
    
    def log(msg):
        """同时打印到控制台和日志文件"""
        print(msg)
        log_file.write(msg + "\n")
    
    log("开始导入class目录中的照片到数据库...")
    
    # 打印当前工作目录
    log(f"当前工作目录: {os.getcwd()}")
    
    # 初始化数据库
    log("初始化数据库...")
    init_db()
    log("数据库初始化完成")
    
    # 获取class目录
    class_dir = get_class_dir()
    log(f"class目录路径: {class_dir}")
    
    if not class_dir.exists():
        log(f"错误: class目录不存在 - {class_dir}")
        log_file.close()
        return
    
    # 列出所有中文名字的子目录
    log(f"扫描class目录: {class_dir}")
    person_dirs = list_person_dirs(class_dir)
    log(f"找到 {len(person_dirs)} 个中文名字的子目录")
    
    # 打印找到的子目录
    log("找到的子目录:")
    for name, _ in person_dirs:
        log(f"  - {name}")
    
    if not person_dirs:
        log("错误: class目录中没有找到中文名字的子目录")
        # 列出所有子目录，看看实际有什么
        log("class目录下的所有子目录:")
        for item in class_dir.iterdir():
            if item.is_dir():
                log(f"  - {item.name}")
        log_file.close()
        return
    
    # 处理每个子目录
    all_results = []
    for name, person_dir in person_dirs:
        log(f"\n处理 {name}...")
        result = process_person(name, person_dir)
        all_results.append(result)
    
    # 统计总结果
    total_persons = len(all_results)
    total_photos = sum(r["total_photos"] for r in all_results)
    total_success = sum(r["success"] for r in all_results)
    total_failed = sum(r["failed"] for r in all_results)
    
    log("\n====================================")
    log("导入完成！")
    log(f"总人数: {total_persons}")
    log(f"总照片数: {total_photos}")
    log(f"成功导入: {total_success}")
    log(f"失败导入: {total_failed}")
    log("====================================")
    
    # 打印失败的详细信息
    if total_failed > 0:
        log("\n失败详情:")
        for result in all_results:
            if result["failed"] > 0:
                log(f"\n{result['name']}:")
                for error in result["errors"]:
                    log(f"  - {error}")
    
    log_file.close()
    log("日志已保存到 import_log.txt")

if __name__ == "__main__":
    main()
