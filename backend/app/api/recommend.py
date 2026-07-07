"""推荐引擎路由：从数据库读取用户画像和素材，调用推荐引擎评分"""

from fastapi import APIRouter, Depends, Body, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, UserStyleProfile
from app.models.asset import HairAsset, OutfitAsset
from app.schemas.recommend import RecommendResponse, RecommendedItem
from app.services.recommender import RecommenderService, UserProfile, AssetInfo

router = APIRouter()
recommender = RecommenderService()


@router.post("/hair", response_model=RecommendResponse)
async def recommend_hair(
    limit: int = Body(default=20, ge=1, le=100),
    exclude_ids: list = Body(default=[]),
    filters: dict = Body(default={}),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """基于用户画像推荐发型"""
    # 1. 获取用户画像
    result = await db.execute(
        select(UserStyleProfile).where(UserStyleProfile.user_id == current_user.id)
    )
    profile_orm = result.scalar_one_or_none()

    profile = UserProfile(
        user_id=current_user.id,
        face_shape=profile_orm.face_shape if profile_orm else None,
        skin_tone=profile_orm.skin_tone if profile_orm else None,
        personality_tags=profile_orm.personality_tags or [] if profile_orm else [],
        style_tags=profile_orm.style_tags or [] if profile_orm else [],
        occasions=profile_orm.occasions or [] if profile_orm else [],
    )

    # 2. 读取所有发型素材
    result = await db.execute(select(HairAsset))
    hairs = result.scalars().all()

    candidates = [
        AssetInfo(
            asset_id=h.id,
            name=h.name,
            asset_type="hair",
            compatible_face_shapes=h.compatible_face_shapes or [],
            compatible_skin_tones=h.compatible_skin_tones or [],
            style_tags=h.tags or [],       # 发型的 tags 作为风格标签
        )
        for h in hairs
    ]

    # 3. 评分排序
    scored = await recommender.recommend(
        profile=profile,
        candidates=candidates,
        top_n=limit,
        exclude_ids=exclude_ids,
    )

    # 4. 构造响应
    items = []
    for s in scored:
        reasons = []
        if s.dimension_scores.get("face_shape", 0) >= 0.8:
            reasons.append("适合你的脸型")
        if s.dimension_scores.get("style", 0) >= 0.5:
            reasons.append("符合你的风格偏好")
        if s.dimension_scores.get("occasion", 0) >= 0.5:
            reasons.append("匹配你的日常场合")

        items.append(RecommendedItem(
            asset_id=s.asset.asset_id,
            asset_type="hair",
            name=s.asset.name,
            score=round(s.score, 4),
            reasons=reasons,
            thumbnail_url="/placeholder-hair.svg",
            detail_url=f"/assets/hair/{s.asset.asset_id}",
        ))

    return RecommendResponse(user_id=current_user.id, items=items, total=len(items))


@router.post("/outfit", response_model=RecommendResponse)
async def recommend_outfit(
    limit: int = Body(default=20, ge=1, le=100),
    exclude_ids: list = Body(default=[]),
    filters: dict = Body(default={}),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """基于用户画像推荐穿搭"""
    # 1. 获取用户画像
    result = await db.execute(
        select(UserStyleProfile).where(UserStyleProfile.user_id == current_user.id)
    )
    profile_orm = result.scalar_one_or_none()

    profile = UserProfile(
        user_id=current_user.id,
        body_type=profile_orm.body_type if profile_orm else None,
        skin_tone=profile_orm.skin_tone if profile_orm else None,
        style_tags=profile_orm.style_tags or [] if profile_orm else [],
        occasions=profile_orm.occasions or [] if profile_orm else [],
        personality_tags=profile_orm.personality_tags or [] if profile_orm else [],
    )

    # 2. 读取所有穿搭素材
    result = await db.execute(select(OutfitAsset))
    outfits = result.scalars().all()

    candidates = [
        AssetInfo(
            asset_id=o.id,
            name=o.name,
            asset_type="outfit",
            compatible_body_types=o.compatible_body_types or [],
            compatible_skin_tones=o.compatible_skin_tones or [],
            style_tags=o.style_tags or [],
            occasion_tags=o.occasion_tags or [],
        )
        for o in outfits
    ]

    # 3. 评分排序
    scored = await recommender.recommend(
        profile=profile,
        candidates=candidates,
        top_n=limit,
        exclude_ids=exclude_ids,
    )

    # 4. 构造响应
    items = []
    for s in scored:
        reasons = []
        if s.dimension_scores.get("body_type", 0) >= 0.8:
            reasons.append("适合你的身材")
        if s.dimension_scores.get("style", 0) >= 0.5:
            reasons.append("符合你的穿衣风格")
        if s.dimension_scores.get("occasion", 0) >= 0.5:
            reasons.append("匹配你的日常场合")

        items.append(RecommendedItem(
            asset_id=s.asset.asset_id,
            asset_type="outfit",
            name=s.asset.name,
            score=round(s.score, 4),
            reasons=reasons,
            thumbnail_url="/placeholder-outfit.svg",
            detail_url=f"/assets/outfit/{s.asset.asset_id}",
        ))

    return RecommendResponse(user_id=current_user.id, items=items, total=len(items))


@router.post("/refresh")
async def refresh_user_profile(db: AsyncSession = Depends(get_db),
                                current_user: User = Depends(get_current_user)):
    """刷新用户画像缓存（预留）"""
    return {"message": "画像已刷新"}
