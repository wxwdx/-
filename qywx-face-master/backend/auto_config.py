import socket
import os
import re

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def update_config(ip):
    config_path = "../config/api.js"
    
    with open(config_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    content = re.sub(
        r"const ApiRootUrl = 'http://[\d.]+:8360/'",
        f"const ApiRootUrl = 'http://{ip}:8360/'",
        content
    )
    
    with open(config_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ 配置已更新: http://{ip}:8360")

if __name__ == "__main__":
    ip = get_local_ip()
    print(f"🔍 检测到当前IP: {ip}")
    update_config(ip)
    print("🚀 启动后端服务器...")
    os.system("python app.py")