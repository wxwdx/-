import base64
import io
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image
import torch
from facenet_pytorch import MTCNN, InceptionResnetV1


# 使用 facenet-pytorch 提供的 MTCNN + FaceNet( InceptionResnetV1 )
_device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
mtcnn = MTCNN(keep_all=True, device=_device)
facenet = InceptionResnetV1(pretrained="vggface2").eval().to(_device)


def decode_base64_image(img_b64: str) -> Image.Image:
    """Decode base64 string to PIL RGB image."""
    try:
        img_bytes = base64.b64decode(img_b64)
        img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        return img
    except Exception as exc:  # noqa: BLE001
        raise ValueError("invalid image data") from exc


def detect_faces(img_b64: str) -> Tuple[int, Dict]:
    """
    使用 MTCNN 检测人脸，返回 (人脸数量, 详细信息).
    详细信息里只放每张人脸的 bbox，字段名仍然使用 facial_area 以兼容 app.py。
    """
    img = decode_base64_image(img_b64)
    boxes, _ = mtcnn.detect(img)

    detections: Dict[str, Dict] = {}
    if boxes is not None:
        for idx, box in enumerate(boxes):
            x1, y1, x2, y2 = [int(v) for v in box]
            detections[str(idx)] = {"facial_area": [x1, y1, x2, y2]}

    face_num = len(detections)
    return face_num, detections


def extract_single_face_embedding(img_b64: str) -> List[float]:
    """
    使用 MTCNN + FaceNet 计算第一张人脸的特征向量。
    """
    img = decode_base64_image(img_b64)

    # 让 MTCNN 返回裁剪好的人脸张量
    faces = mtcnn(img)
    if faces is None:
        raise ValueError("no face detected")

    # 如果有多张，只取第一张
    if faces.ndim == 3:
        face_tensor = faces.unsqueeze(0)  # (1, 3, 160, 160)
    else:
        face_tensor = faces[0].unsqueeze(0)

    face_tensor = face_tensor.to(_device)

    with torch.no_grad():
        emb = facenet(face_tensor)  # (1, 512)

    vec = emb[0].cpu().numpy().astype("float32")
    # 再做一次 L2 归一化
    norm = np.linalg.norm(vec) + 1e-6
    vec = vec / norm
    return vec.tolist()


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-6))


def parse_embedding(text: str) -> np.ndarray:
    values = [float(x) for x in text.split(",") if x]
    return np.asarray(values, dtype="float32")


