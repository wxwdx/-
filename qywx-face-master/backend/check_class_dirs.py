#!/usr/bin/env python3
"""
检查class目录中所有中文名字子目录的情况
"""

from pathlib import Path

def get_class_dir() -> Path:
    """获取class目录路径"""
    return Path(r"C:\Users\ASUS\Desktop\微信小程序\class")

def list_person_dirs(class_dir: Path):
    """列出class目录下的所有中文名字子目录"""
    person_dirs = []
    for item in class_dir.iterdir():
        if item.is_dir():
            has_chinese = any('\u4e00' <= c <= '\u9fff' for c in item.name)
            person_dirs.append((item.name, has_chinese, item))
    return person_dirs

def check_dirs():
    """检查所有目录"""
    class_dir = get_class_dir()
    print(f"class目录: {class_dir}")
    print(f"是否存在: {class_dir.exists()}")
    
    if not class_dir.exists():
        return
    
    dirs = list_person_dirs(class_dir)
    print(f"\n总目录数: {len(dirs)}")
    print("\n目录详情:")
    
    chinese_dirs = []
    for name, has_chinese, path in dirs:
        if has_chinese:
            chinese_dirs.append((name, path))
        print(f"  - {name} (中文: {has_chinese})")
    
    print(f"\n中文名字目录数: {len(chinese_dirs)}")
    
    # 检查每个中文名字目录中的图片文件
    print("\n中文名字目录中的图片文件:")
    for name, path in chinese_dirs:
        img_files = []
        for item in path.iterdir():
            if item.is_file() and item.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
                img_files.append(item.name)
        print(f"  {name}: {len(img_files)} 张图片")
        if img_files:
            print(f"    示例: {img_files[:3]}")

if __name__ == "__main__":
    check_dirs()
