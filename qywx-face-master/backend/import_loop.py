#!/usr/bin/env python3
"""
循环导入直到所有照片都被导入
"""

import subprocess
import sys
import time

def main():
    """主函数"""
    print("开始循环导入照片...")
    print("按 Ctrl+C 停止")
    
    count = 0
    while True:
        count += 1
        print(f"\n第 {count} 次运行导入脚本...")
        
        # 运行导入脚本
        result = subprocess.run(
            [sys.executable, "import_all.py"],
            capture_output=True,
            text=True
        )
        
        # 检查是否有新数据被导入
        if "成功导入" in result.stdout:
            print("有新照片被导入，继续...")
        else:
            print("没有新照片被导入，可能已经完成")
            break
        
        # 短暂暂停
        time.sleep(1)
    
    print(f"\n导入完成！共运行 {count} 次")

if __name__ == "__main__":
    main()
