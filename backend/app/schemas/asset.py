"""素材库相关 Pydantic Schema"""

from pydantic import BaseModel
from typing import List, Optional, Any


class HairAssetSchema(BaseModel):
    """发型素材"""
    model_config = {"from_attributes": True, "protected_namespaces": ()}

    id: str
    name: str
    category: str                    # short/medium/long/bald/etc
    tags: List[str] = []
    compatible_face_shapes: List[str] = []
    compatible_skin_tones: List[str] = []
    thumbnail_url: str
    model_ref_url: Optional[str] = None
    extra_metadata: dict = {}


class OutfitAssetSchema(BaseModel):
    """穿搭素材"""
    model_config = {"from_attributes": True, "protected_namespaces": ()}

    id: str
    name: str
    category: str                    # top/bottom/dress/outer/full_body
    tags: List[str] = []
    compatible_body_types: List[str] = []
    compatible_skin_tones: List[str] = []
    season_tags: List[str] = []      # spring/summer/autumn/winter
    style_tags: List[str] = []       # casual/business/sport/vintage/etc
    occasion_tags: List[str] = []    # daily/meeting/party/date/sport
    thumbnail_url: str
    model_ref_url: Optional[str] = None
    extra_metadata: dict = {}


class AssetPage(BaseModel):
    """分页结果"""
    items: List[Any]
    total: int
    page: int
    page_size: int
