#!/usr/bin/env python3
"""
测试导入脚本的基本功能
"""

import os
from pathlib import Path

# 测试路径
class_dir = Path(r"C:\Users\ASUS\Desktop\微信小程序\class")
print(f"class目录路径: {class_dir}")
print(f"class目录是否存在: {class_dir.exists()}")

# 测试列出子目录
if class_dir.exists():
    print("\nclass目录下的子目录:")
    for item in class_dir.iterdir():
        if item.is_dir():
            print(f"  - {item.name}")
            # 检查是否包含中文
            has_chinese = any('\u4e00' <= c <= '\u9fff' for c in item.name)
            print(f"    包含中文: {has_chinese}")
