from fastapi import APIRouter

from app.api.users import router as users_router
from app.api.assets import router as assets_router
from app.api.admin import router as admin_router
from app.api.recommend import router as recommend_router
from app.api.generate import router as generate_router
from app.api.feedback import router as feedback_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(users_router, prefix="/users", tags=["用户"])
api_router.include_router(assets_router, prefix="/assets", tags=["素材库"])
api_router.include_router(admin_router, prefix="/admin", tags=["素材管理"])
api_router.include_router(recommend_router, prefix="/recommend", tags=["推荐"])
api_router.include_router(generate_router, prefix="/generate", tags=["AI生成"])
api_router.include_router(feedback_router, prefix="/feedback", tags=["反馈"])
