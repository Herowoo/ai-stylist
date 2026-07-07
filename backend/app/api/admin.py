"""素材库管理 API（CRUD）：需要管理员 Token"""

from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.asset import HairAsset, OutfitAsset
from app.schemas.asset import HairAssetSchema, OutfitAssetSchema

router = APIRouter()


async def _require_admin(current_user: User = Depends(get_current_user)):
    """管理员检查（当前为简化版，所有登录用户均可管理）"""
    return current_user


# ── 发型素材 CRUD ──

@router.post("/hair", response_model=HairAssetSchema)
async def create_hair(data: dict = Body(...), db: AsyncSession = Depends(get_db),
                      admin: User = Depends(_require_admin)):
    """新增发型素材"""
    asset = HairAsset(
        name=data.get("name", ""),
        category=data.get("category", "medium"),
        gender=data.get("gender", "female"),
        tags=data.get("tags", []),
        compatible_face_shapes=data.get("compatible_face_shapes", []),
        compatible_skin_tones=data.get("compatible_skin_tones", []),
        thumbnail_url=data.get("thumbnail_url", ""),
    )
    db.add(asset)
    await db.commit()
    await db.refresh(asset)
    return asset


@router.put("/hair/{asset_id}", response_model=HairAssetSchema)
async def update_hair(asset_id: str, data: dict = Body(...), db: AsyncSession = Depends(get_db),
                      admin: User = Depends(_require_admin)):
    """编辑发型素材"""
    result = await db.execute(select(HairAsset).where(HairAsset.id == asset_id))
    asset = result.scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="素材不存在")

    for field in ("name", "category", "gender", "tags",
                  "compatible_face_shapes", "compatible_skin_tones", "thumbnail_url"):
        if field in data:
            setattr(asset, field, data[field])
    await db.commit()
    await db.refresh(asset)
    return asset


@router.delete("/hair/{asset_id}")
async def delete_hair(asset_id: str, db: AsyncSession = Depends(get_db),
                      admin: User = Depends(_require_admin)):
    """删除发型素材"""
    result = await db.execute(select(HairAsset).where(HairAsset.id == asset_id))
    asset = result.scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="素材不存在")
    await db.delete(asset)
    await db.commit()
    return {"message": "已删除"}


# ── 穿搭素材 CRUD ──

@router.post("/outfit", response_model=OutfitAssetSchema)
async def create_outfit(data: dict = Body(...), db: AsyncSession = Depends(get_db),
                        admin: User = Depends(_require_admin)):
    """新增穿搭素材"""
    asset = OutfitAsset(
        name=data.get("name", ""),
        category=data.get("category", "top"),
        gender=data.get("gender", "female"),
        tags=data.get("tags", []),
        compatible_body_types=data.get("compatible_body_types", []),
        compatible_skin_tones=data.get("compatible_skin_tones", []),
        season_tags=data.get("season_tags", []),
        style_tags=data.get("style_tags", []),
        occasion_tags=data.get("occasion_tags", []),
        thumbnail_url=data.get("thumbnail_url", ""),
    )
    db.add(asset)
    await db.commit()
    await db.refresh(asset)
    return asset


@router.put("/outfit/{asset_id}", response_model=OutfitAssetSchema)
async def update_outfit(asset_id: str, data: dict = Body(...), db: AsyncSession = Depends(get_db),
                        admin: User = Depends(_require_admin)):
    """编辑穿搭素材"""
    result = await db.execute(select(OutfitAsset).where(OutfitAsset.id == asset_id))
    asset = result.scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="素材不存在")

    for field in ("name", "category", "gender", "tags",
                  "compatible_body_types", "compatible_skin_tones",
                  "season_tags", "style_tags", "occasion_tags", "thumbnail_url"):
        if field in data:
            setattr(asset, field, data[field])
    await db.commit()
    await db.refresh(asset)
    return asset


@router.delete("/outfit/{asset_id}")
async def delete_outfit(asset_id: str, db: AsyncSession = Depends(get_db),
                        admin: User = Depends(_require_admin)):
    """删除穿搭素材"""
    result = await db.execute(select(OutfitAsset).where(OutfitAsset.id == asset_id))
    asset = result.scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="素材不存在")
    await db.delete(asset)
    await db.commit()
    return {"message": "已删除"}
