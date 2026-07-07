"""素材库路由：发型素材、穿搭素材的列表和详情（读数据库）"""

from fastapi import APIRouter, Query, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional

from app.core.database import get_db
from app.models.asset import HairAsset, OutfitAsset
from app.schemas.asset import HairAssetSchema, OutfitAssetSchema, AssetPage

router = APIRouter()


@router.get("/hair", response_model=AssetPage)
async def list_hair_assets(
    gender: Optional[str] = Query(None, description="性别过滤: male/female"),
    length: Optional[str] = Query(None, description="长度: short/medium/long"),
    face_shape: Optional[str] = Query(None, description="脸型适配: round/oval/square/heart/diamond"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """获取发型素材列表"""
    query = select(HairAsset)
    if gender:
        query = query.where(HairAsset.gender == gender)
    if length:
        query = query.where(HairAsset.category == length)

    # 总数
    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar() or 0

    # 分页
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    items = result.scalars().all()

    return AssetPage(
        items=[HairAssetSchema.model_validate(h) for h in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/outfit", response_model=AssetPage)
async def list_outfit_assets(
    category: Optional[str] = Query(None, description="品类: top/bottom/dress/outer"),
    style: Optional[str] = Query(None, description="风格: casual/business/sport/sweet/vintage/etc"),
    season: Optional[str] = Query(None, description="季节"),
    occasion: Optional[str] = Query(None, description="场合: daily/meeting/party/date/sport"),
    body_type: Optional[str] = Query(None, description="体型适配: pear/apple/hourglass/rectangle"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """获取穿搭素材列表"""
    query = select(OutfitAsset)
    if category:
        query = query.where(OutfitAsset.category == category)

    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar() or 0

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    items = result.scalars().all()

    return AssetPage(
        items=[OutfitAssetSchema.model_validate(o) for o in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/hair/{asset_id}", response_model=HairAssetSchema)
async def get_hair_asset_detail(asset_id: str, db: AsyncSession = Depends(get_db)):
    """发型素材详情"""
    result = await db.execute(select(HairAsset).where(HairAsset.id == asset_id))
    asset = result.scalar_one_or_none()
    return HairAssetSchema.model_validate(asset)


@router.get("/outfit/{asset_id}", response_model=OutfitAssetSchema)
async def get_outfit_asset_detail(asset_id: str, db: AsyncSession = Depends(get_db)):
    """穿搭素材详情"""
    result = await db.execute(select(OutfitAsset).where(OutfitAsset.id == asset_id))
    asset = result.scalar_one_or_none()
    return OutfitAssetSchema.model_validate(asset)
