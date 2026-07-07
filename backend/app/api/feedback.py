"""用户反馈路由：记录选择/收藏/评分反馈，查询历史"""

from fastapi import APIRouter, Depends, Body, Query
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.feedback import RecommendationLog

router = APIRouter()


@router.post("")
async def submit_feedback(
    asset_id: str = Body(...),
    asset_type: str = Body(...),
    action: str = Body(...),
    score: Optional[float] = Body(None),
    rank: Optional[int] = Body(None),
    rating: Optional[int] = Body(None, ge=1, le=5),
    is_generated: Optional[bool] = Body(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """提交用户反馈（选择/收藏/评分等）"""
    log = RecommendationLog(
        user_id=current_user.id,
        asset_id=asset_id,
        asset_type=asset_type,
        action=action,
        recommended_score=score,
        recommended_rank=rank,
        user_rating=rating,
        is_generated=1 if is_generated else 0,
    )
    db.add(log)
    await db.commit()
    return {"message": "反馈已记录"}


@router.get("/history")
async def get_feedback_history(
    asset_type: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """查询当前用户的反馈历史"""
    query = select(RecommendationLog).where(
        RecommendationLog.user_id == current_user.id
    )
    if asset_type:
        query = query.where(RecommendationLog.asset_type == asset_type)
    if action:
        query = query.where(RecommendationLog.action == action)
    query = query.order_by(desc(RecommendationLog.created_at)).limit(limit)

    result = await db.execute(query)
    logs = result.scalars().all()

    return {
        "items": [
            {
                "id": log.id,
                "asset_id": log.asset_id,
                "asset_type": log.asset_type,
                "action": log.action,
                "score": log.recommended_score,
                "rank": log.recommended_rank,
                "rating": log.user_rating,
                "is_generated": bool(log.is_generated),
                "created_at": log.created_at.isoformat() if log.created_at else None,
            }
            for log in logs
        ],
        "total": len(logs),
    }
