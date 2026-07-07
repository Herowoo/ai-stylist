"""Celery 应用配置"""

from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "ai_stylist",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks.ai_generation"],
)

celery_app.conf.update(
    task_track_started=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    result_expires=3600 * 24 * 7,  # 结果保留7天
)
