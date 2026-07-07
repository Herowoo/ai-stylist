"""推荐引擎相关 Pydantic Schema"""

from pydantic import BaseModel, Field
from typing import List, Optional


class RecommendRequest(BaseModel):
    """推荐请求"""
    user_id: Optional[str] = None  # 服务端从 Token 获取，客户端可不传
    limit: int = Field(default=20, ge=1, le=100)
    exclude_ids: List[str] = []
    filters: dict = {}  # 额外的过滤条件


class RecommendedItem(BaseModel):
    """推荐结果中的单个项目"""
    asset_id: str
    asset_type: str  # hair / outfit
    name: str = ""   # 素材名称
    score: float
    reasons: List[str] = []  # ["适合你的圆脸", "与你喜欢的简约风匹配"]
    thumbnail_url: str
    detail_url: str


class RecommendResponse(BaseModel):
    """推荐响应"""
    user_id: str
    items: List[RecommendedItem]
    total: int
