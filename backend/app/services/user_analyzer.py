"""用户画像自动分析服务

使用 MediaPipe Tasks API + 本地模型进行人脸分析：
- 478 个面部关键点
- 脸型分类（基于关键点比例）
- 肤色提取（LAB 空间聚类）
- 年龄估计（基于皮肤纹理）
- 发色提取
"""

from typing import Dict, Tuple
import os
import numpy as np
import cv2

# 模型路径
_MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "models",
    "face_landmarker.task",
)

_FACE_LANDMARKER = None


def _get_face_landmarker():
    global _FACE_LANDMARKER
    if _FACE_LANDMARKER is None:
        from mediapipe.tasks import python
        from mediapipe.tasks.python import vision
        from mediapipe.tasks.python.core import base_options

        if not os.path.exists(_MODEL_PATH):
            raise FileNotFoundError(
                f"MediaPipe model not found at {_MODEL_PATH}. "
                "Run: python -c \"import urllib.request; "
                "url='https://storage.googleapis.com/mediapipe-models/"
                "face_landmarker/face_landmarker/float16/1/"
                "face_landmarker.task'; "
                "urllib.request.urlretrieve(url, 'models/face_landmarker.task')\""
            )

        options = vision.FaceLandmarkerOptions(
            base_options=base_options.BaseOptions(model_asset_path=_MODEL_PATH),
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False,
            num_faces=1,
        )
        _FACE_LANDMARKER = vision.FaceLandmarker.create_from_options(options)
    return _FACE_LANDMARKER


# ── 脸型分类 ──

def _classify_face_shape(landmarks, img_w: int, img_h: int) -> Tuple[str, float]:
    def pt(idx):
        return landmarks[idx].x * img_w, landmarks[idx].y * img_h

    forehead = pt(10)
    chin = pt(152)
    left_temple = pt(234)
    right_temple = pt(454)
    left_jaw = pt(58)
    right_jaw = pt(288)

    face_height = abs(chin[1] - forehead[1])
    face_width = abs(right_temple[0] - left_temple[0])
    jaw_width = abs(right_jaw[0] - left_jaw[0])

    if face_width == 0:
        return "oval", 0.0

    ratio = face_width / face_height
    jaw_ratio = jaw_width / face_width

    if ratio > 0.95:
        shape = "round"
        confidence = min(0.8, 0.5 + (ratio - 0.95) * 2)
    elif ratio > 0.85:
        if jaw_ratio > 0.82:
            shape = "square"
            confidence = 0.6 + (jaw_ratio - 0.82) * 2
        else:
            shape = "oval"
            confidence = 0.7
    elif ratio > 0.75:
        if jaw_ratio < 0.7:
            shape = "heart"
            confidence = 0.6
        else:
            shape = "oval"
            confidence = 0.5
    else:
        shape = "diamond"
        confidence = 0.5

    return shape, min(confidence, 0.95)


# ── 肤色分析 ──

def _analyze_skin_tone(face_img: np.ndarray) -> Tuple[str, str, float]:
    if face_img.size == 0:
        return "neutral", "#F5D0B5", 0.0

    h, w = face_img.shape[:2]
    cheek_roi = face_img[int(h * 0.4):int(h * 0.7), int(w * 0.2):int(w * 0.8)]
    if cheek_roi.size == 0:
        return "neutral", "#F5D0B5", 0.0

    median_color = np.median(cheek_roi, axis=(0, 1)).astype(np.uint8)
    b, g, r = median_color
    hex_color = f"#{r:02x}{g:02x}{b:02x}"

    lab = cv2.cvtColor(np.uint8([[median_color]]), cv2.COLOR_BGR2LAB)[0][0]
    _, a, _ = lab

    if a > 5:
        tone = "warm"
    elif a < -3:
        tone = "cool"
    else:
        tone = "neutral"

    confidence = min(0.7, 0.4 + abs(a) * 0.03)
    return tone, hex_color, confidence


# ── 年龄估计 ──

def _estimate_age_range(face_img: np.ndarray) -> Tuple[str, float]:
    if face_img.size == 0:
        return "25-30", 0.0

    gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()

    if laplacian_var > 150:
        age_range = "18-25"
        conf = 0.4
    elif laplacian_var > 100:
        age_range = "25-35"
        conf = 0.4
    elif laplacian_var > 60:
        age_range = "35-50"
        conf = 0.35
    else:
        age_range = "50+"
        conf = 0.3

    return age_range, conf


# ── 发色提取 ──

def _extract_hair_color(face_img: np.ndarray, landmarks, img_w: int, img_h: int) -> Tuple[str, float]:
    if face_img.size == 0 or not landmarks:
        return "#4a3728", 0.0

    forehead_y = int(landmarks[10].y * img_h)
    top_y = max(0, forehead_y - int(img_h * 0.15))
    left_x = int(img_w * 0.25)
    right_x = int(img_w * 0.75)

    hair_roi = face_img[top_y:forehead_y, left_x:right_x]
    if hair_roi.size == 0:
        return "#4a3728", 0.0

    median = np.median(hair_roi, axis=(0, 1)).astype(np.uint8)
    b, g, r = median
    return f"#{r:02x}{g:02x}{b:02x}", 0.5


class UserAnalyzerService:
    """用户照片分析服务——使用 MediaPipe 自动提取肖像特征"""

    async def analyze(self, image_bytes: bytes) -> Dict:
        """分析用户照片，返回画像特征"""
        try:
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img is None:
                return self._empty_result("图片解码失败")

            h, w = img.shape[:2]

            # MediaPipe FaceLandmarker
            import mediapipe as mp
            from mediapipe.tasks.python import vision

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB),
            )
            face_landmarker = _get_face_landmarker()
            result = face_landmarker.detect(mp_image)

            if not result.face_landmarks:
                return self._empty_result("未检测到人脸")

            landmarks = result.face_landmarks[0]

            # 并行分析
            face_shape, face_conf = _classify_face_shape(landmarks, w, h)
            skin_tone, skin_hex, skin_conf = _analyze_skin_tone(img)
            age_range, age_conf = _estimate_age_range(img)
            hair_hex, hair_conf = _extract_hair_color(img, landmarks, w, h)

            return {
                "face_shape": {"shape": face_shape, "confidence": round(face_conf, 2)},
                "skin_tone": {"tone": skin_tone, "hex": skin_hex, "confidence": round(skin_conf, 2)},
                "body_type": {"type": "unknown", "confidence": 0.0},
                "estimated_age_range": {"range": age_range, "confidence": round(age_conf, 2)},
                "hair_color": {"hex": hair_hex, "confidence": round(hair_conf, 2)},
            }

        except Exception as e:
            return self._empty_result(str(e))

    def _empty_result(self, reason: str = ""):
        return {
            "face_shape": {"shape": "oval", "confidence": 0.0},
            "skin_tone": {"tone": "neutral", "hex": "#F5D0B5", "confidence": 0.0},
            "body_type": {"type": "unknown", "confidence": 0.0},
            "estimated_age_range": {"range": "25-30", "confidence": 0.0},
            "hair_color": {"hex": "#4a3728", "confidence": 0.0},
            "error": reason,
        }


user_analyzer = UserAnalyzerService()
