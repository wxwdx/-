# 校园门禁人脸识别后端（Flask + RetinaFace + SQLite）

这个 `backend` 目录里的代码是给你当前微信小程序前端使用的简单后端示例，核心功能：

- 使用 **Flask** 提供 HTTP 接口；
- 使用 **RetinaFace** 做人脸检测，并做一个简单的人脸特征向量；
- 使用 **SQLite** 持久化保存学生信息和人脸特征；
- 接口路径全部适配前端 `config/api.js` 里配置的地址。

## 目录结构

- `app.py`：Flask 入口，所有 HTTP 接口都在这里；
- `db.py`：SQLite 数据库初始化和读写封装；
- `face_utils.py`：图片 base64 解码、人脸检测、特征向量计算、相似度计算；
- `requirements.txt`：后端需要安装的 Python 依赖。

## 安装依赖

建议在独立的虚拟环境里运行：

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

## 启动后端

```bash
cd backend
venv\Scripts\activate  # Windows
python app.py
```

默认会监听在 `http://0.0.0.0:8360/`，和前端 `config/api.js` 里的 `ApiRootUrl` 保持一致。

## 主要接口说明

- `POST /aip/faceClient/faceDetect`
  - 请求体：`{ "img": "<base64>" }`
  - 返回：`{ errno:0, data:{ face_num: N } }`

- `POST /aip/faceClient/faceAdd`
  - 单个用户注册（前端“拍照并注册”按钮）
  - 请求体：`{ "img": "<base64>", "username": "张三" }`
  - 返回里包含 `face_token`，前端只判断是否非空。

- `POST /aip/faceClient/faceBatchAdd`
  - 批量导入学生数据（学号 + 姓名 + 人脸）
  - 请求体：
    ```json
    {
      "users": [
        { "studentId": "20230001", "name": "张三", "img": "<base64>" }
      ]
    }
    ```

- `POST /aip/faceClient/faceSearch`
  - 人脸识别（门禁识别界面）
  - 请求体：`{ "img": "<base64>" }`
  - 返回示例：
    ```json
    {
      "errno": 0,
      "data": {
        "match": true,
        "name": "张三",
        "studentId": "20230001",
        "score": 0.92
      }
    }
    ```

> 注意：这里的人脸特征提取是为了演示写得比较简单（使用 RetinaFace 检测 + 灰度向量）。如果你要做正式项目，可以把 `face_utils.extract_single_face_embedding` 替换为 ArcFace 等更专业的模型。  

