#!/usr/bin/env python3
"""
测试人脸识别功能
"""

import base64
from pathlib import Path

# 导入现有的模块
from face_utils import extract_single_face_embedding, cosine_similarity, parse_embedding
from db import get_all_embeddings

def image_to_base64(image_path: Path) -> str:
    """将图片转换为base64编码"""
    with open(image_path, 'rb') as f:
        image_data = f.read()
    return base64.b64encode(image_data).decode('utf-8')

def test_face_recognition():
    """测试人脸识别功能"""
    print("开始测试人脸识别功能...")
    
    # 获取数据库中的所有人脸特征
    all_rows = get_all_embeddings()
    print(f"数据库中有 {len(all_rows)} 个人脸特征")
    
    if not all_rows:
        print("数据库中没有人脸数据")
        return
    
    # 测试识别效果
    print("\n测试识别效果:")
    
    # 模拟人脸识别过程
    def recognize_face(img_b64):
        try:
            # 提取人脸特征向量
            query_emb = extract_single_face_embedding(img_b64)
            
            # 转换为numpy数组
            q = parse_embedding(",".join(f"{x:.6f}" for x in query_emb))
            
            # 查找最相似的人脸
            best_score = -1.0
            best = None
            
            for person_id, student_id, name, emb_text in all_rows:
                emb_vec = parse_embedding(emb_text)
                if emb_vec.size == 0:
                    continue
                score = cosine_similarity(q, emb_vec)
                if score > best_score:
                    best_score = score
                    best = {"person_id": person_id, "studentId": student_id, "name": name}
            
            # 设置相似度阈值
            threshold = 0.7
            if best and best_score >= threshold:
                return {
                    "match": True,
                    "name": best["name"],
                    "studentId": best["studentId"],
                    "score": float(best_score),
                }
            else:
                return {"match": False, "score": float(best_score)}
        except Exception as e:
            return {"match": False, "error": str(e)}
    
    # 测试class目录中的一些图片
    class_dir = Path(r"C:\Users\ASUS\Desktop\微信小程序\class")
    
    # 测试前5个中文名字目录的第一张图片
    test_dirs = []
    for item in class_dir.iterdir():
        if item.is_dir() and any('\u4e00' <= c <= '\u9fff' for c in item.name):
            test_dirs.append(item)
            if len(test_dirs) >= 5:
                break
    
    print(f"测试 {len(test_dirs)} 个目录的图片")
    
    for test_dir in test_dirs:
        # 找到第一张图片
        img_file = None
        for item in test_dir.iterdir():
            if item.is_file() and item.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
                img_file = item
                break
        
        if img_file:
            print(f"\n测试 {test_dir.name}/{img_file.name}:")
            try:
                img_b64 = image_to_base64(img_file)
                result = recognize_face(img_b64)
                if result.get("match"):
                    print(f"  识别结果: {result['name']} (相似度: {result['score']:.4f})")
                else:
                    print(f"  未识别到匹配结果 (最高相似度: {result.get('score', 0):.4f})")
            except Exception as e:
                print(f"  测试失败: {str(e)}")
        else:
            print(f"  目录中没有图片文件")

if __name__ == "__main__":
    test_face_recognition()
