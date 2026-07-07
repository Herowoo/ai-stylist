"""应用配置管理"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 应用
    APP_NAME: str = "AI Stylist"
    DEBUG: bool = False

    # 数据库
    DATABASE_URL: str = "sqlite+aiosqlite:///./ai_stylist.db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # MinIO / S3 存储
    STORAGE_ENDPOINT: str = "localhost:9000"
    STORAGE_ACCESS_KEY: str = "minioadmin"
    STORAGE_SECRET_KEY: str = "minioadmin123"
    STORAGE_BUCKET_PHOTOS: str = "user-photos"
    STORAGE_BUCKET_ASSETS: str = "style-assets"
    STORAGE_BUCKET_GENERATED: str = "generated-results"
    STORAGE_USE_SSL: bool = False

    # AI 模型 (GPU 相关)
    AI_DEVICE: str = "cpu"  # cuda / cpu
    AI_MODEL_CACHE_DIR: str = "./models"

    # 推荐引擎权重默认值
    RECOMMEND_WEIGHT_FACE_SHAPE: float = 0.15
    RECOMMEND_WEIGHT_SKIN_TONE: float = 0.10
    RECOMMEND_WEIGHT_BODY_TYPE: float = 0.15
    RECOMMEND_WEIGHT_STYLE: float = 0.25
    RECOMMEND_WEIGHT_OCCASION: float = 0.15
    RECOMMEND_WEIGHT_PERSONALITY: float = 0.10
    RECOMMEND_WEIGHT_CLIP: float = 0.10

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"

    # JWT
    SECRET_KEY: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
