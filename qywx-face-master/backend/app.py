from __future__ import annotations

import json
import socket
from typing import Any, Dict, List

from flask import Flask, jsonify, request
from flask_cors import CORS

from db import add_face, get_all_embeddings, get_or_create_person, init_db
from face_utils import (
    cosine_similarity,
    detect_faces,
    extract_single_face_embedding,
    parse_embedding,
)

app = Flask(__name__)
CORS(app)


def get_local_ips() -> List[str]:
    """获取所有本地网络接口的IP地址"""
    ips = []
    try:
        # 获取主机名
        hostname = socket.gethostname()
        # 获取所有IP地址
        addresses = socket.getaddrinfo(hostname, None)
        
        for addr in addresses:
            ip = addr[4][0]
            # 过滤IPv6和本地回环地址
            if ip.startswith('192.168.') or ip.startswith('172.') or ip.startswith('10.'):
                if ip not in ips:
                    ips.append(ip)
    except Exception:
        pass
    
    return ips


def ok(data: Any | None = None, **extra):
    """统一成功响应格式，兼容小程序现有代码."""
    payload: Dict[str, Any] = {"errno": 0}
    if data is not None:
        payload["data"] = data
    payload.update(extra)
    return jsonify(payload)


def error(msg: str, errno: int = 1, status: int = 400):
    return jsonify({"errno": errno, "errmsg": msg}), status


def _setup():
    # 直接在模块加载时初始化一次数据库（Flask 3 已移除 before_first_request）
    init_db()

_setup()


@app.route("/aip/faceClient/faceDetect", methods=["POST"])
def face_detect():
    """
    人脸检测：只返回图片里检测到的人脸数量。
    请求体: { "img": "<base64>" }
    响应: { errno:0, data: { face_num: N } }
    """
    body = request.get_json(silent=True) or {}
    img_b64 = body.get("img")
    if not img_b64:
        return error("missing img")

    try:
        face_num, _ = detect_faces(img_b64)
    except Exception as exc:  # noqa: BLE001
        return error(f"detect failed: {exc}")

    return ok({"face_num": face_num})


@app.route("/aip/faceClient/faceAdd", methods=["POST"])
def face_add():
    """
    单个用户注册人脸.
    请求体: { "img": "<base64>", "username": "张三" }

    为了方便，小程序里传的 username 就当作名字。
    """
    body = request.get_json(silent=True) or {}
    img_b64 = body.get("img")
    username = body.get("username")
    if not img_b64 or not username:
        return error("missing img or username")

    try:
        embedding = extract_single_face_embedding(img_b64)
    except Exception as exc:  # noqa: BLE001
        return error(f"extract embedding failed: {exc}")

    person_id = get_or_create_person(username=username, name=username)
    face_id = add_face(person_id, embedding)

    # 小程序旧代码只校验 face_token 是否非空
    return ok(
        {
            "person_id": person_id,
            "username": username,
        },
        face_token=str(face_id),
    )


@app.route("/aip/faceClient/faceBatchAdd", methods=["POST"])
def face_batch_add():
    """
    批量导入学生人脸.

    请求体:
    {
      "users": [
        { "name": "张三", "img": "<base64>" },
        ...
      ]
    }
    """
    body = request.get_json(silent=True) or {}
    users = body.get("users") or []
    if not isinstance(users, list) or not users:
        return error("users must be non-empty list")

    results = []
    for u in users:
        name = (u.get("name") or "").strip()
        img_b64 = u.get("img")
        if not name or not img_b64:
            results.append(
                {"name": name, "status": "skipped", "reason": "missing field"}
            )
            continue
        try:
            embedding = extract_single_face_embedding(img_b64)
            person_id = get_or_create_person(name=name, username=name)
            face_id = add_face(person_id, embedding)
            results.append(
                {
                    "name": name,
                    "status": "ok",
                    "face_token": str(face_id),
                }
            )
        except Exception as exc:  # noqa: BLE001
            results.append(
                {"name": name, "status": "error", "reason": str(exc)}
            )

    return ok({"results": results})


@app.route("/aip/faceClient/faceSearch", methods=["POST"])
def face_search():
    """
    人脸搜索：将摄像头拍到的脸和数据库中 embedding 做相似度对比.

    请求体: { "img": "<base64>" }
    响应 data 示例:
    {
      "match": true,
      "name": "张三",
      "studentId": "20230001",
      "score": 0.92
    }
    """
    body = request.get_json(silent=True) or {}
    img_b64 = body.get("img")
    if not img_b64:
        return error("missing img")

    try:
        query_emb = extract_single_face_embedding(img_b64)
    except Exception as exc:  # noqa: BLE001
        return error(f"extract embedding failed: {exc}")

    all_rows = get_all_embeddings()
    if not all_rows:
        return ok({"match": False, "reason": "database is empty"})

    q = parse_embedding(",".join(f"{x:.6f}" for x in query_emb))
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

    # 设置相似度阈值，只有超过阈值才认为匹配成功
    threshold = 0.7
    if best and best_score >= threshold:
        data = {
            "match": True,
            "name": best["name"],
            "studentId": best["studentId"],
            "score": float(best_score),
        }
    else:
        data = {"match": False, "score": float(best_score)}

    return ok(data)


@app.route("/user/login/loginByWechat", methods=["POST"])
def login_stub():
    """
    简单的微信登录占位接口，只要被调用就返回一个假用户。

    方便复用项目原来的登录逻辑，不做真正微信鉴权。
    """
    fake_user = {
        "userInfo": {"username": "test_user", "nickname": "测试用户"},
        "token": "demo-token",
    }
    return ok(fake_user)


@app.route("/api/server/info", methods=["GET"])
def get_server_info():
    """
    获取服务器信息，用于前端自动匹配后端地址
    """
    local_ips = get_local_ips()
    return ok({
        "ips": local_ips,
        "port": 8360,
        "message": "人脸识别服务器"
    })


if __name__ == "__main__":
    # 获取所有本地IP地址
    local_ips = get_local_ips()
    
    # 打印服务器启动信息
    print("=" * 60)
    print("人脸识别后端服务启动中...")
    print("=" * 60)
    print(f"服务端口: 8360")
    print("本地访问地址:")
    print(f"  http://127.0.0.1:8360")
    for ip in local_ips:
        print(f"  http://{ip}:8360")
    print("=" * 60)
    print("按 Ctrl+C 停止服务")
    print("=" * 60)
    
    # 启动服务
    app.run(host="0.0.0.0", port=8360, debug=True)

