#!/usr/bin/env python3
"""
统计class目录中所有照片的数量
"""

from pathlib import Path

def get_class_dir() -> Path:
    """获取class目录路径"""
    return Path(r"C:\Users\ASUS\Desktop\微信小程序\class")

def count_photos():
    """统计照片数量"""
    class_dir = get_class_dir()
    
    if not class_dir.exists():
        print(f"错误: class目录不存在 - {class_dir}")
        return
    
    total_photos = 0
    person_dirs = []
    
    # 遍历所有中文名字的子目录
    for item in class_dir.iterdir():
        if item.is_dir() and any('\u4e00' <= c <= '\u9fff' for c in item.name):
            # 统计该目录中的图片文件
            photo_count = 0
            for img_file in item.iterdir():
                if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
                    photo_count += 1
            
            person_dirs.append((item.name, photo_count))
            total_photos += photo_count
    
    # 打印结果
    print(f"共找到 {len(person_dirs)} 个中文名字目录")
    print(f"总照片数量: {total_photos}")
    print("\n每个目录的照片数量:")
    
    # 按照片数量排序
    person_dirs.sort(key=lambda x: x[1], reverse=True)
    
    for name, count in person_dirs:
        print(f"  {name}: {count} 张")

if __name__ == "__main__":
    count_photos()
