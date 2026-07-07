"""Celery 异步任务定义"""

from app.tasks.celery_app import celery_app
from app.tasks.ai_generation import generate_tryon
