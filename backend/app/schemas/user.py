"""用户相关 Pydantic Schema"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class UserProfile(BaseModel):
    """用户画像"""
    user_id: str
    gender: Optional[str] = None
    age: Optional[int] = None

    # AI 自动提取的画像
    face_shape: Optional[str] = None      # round/oval/square/heart/diamond
    skin_tone: Optional[str] = None       # warm/cool/neutral
    body_type: Optional[str] = None       # pear/apple/hourglass/rectangle/inverted_triangle
    estimated_age_range: Optional[str] = None
    hair_color: Optional[str] = None

    # 用户主动提供的画像
    personality_tags: List[str] = []      # ["开朗活泼", "文静内敛", ...]
    style_preferences: List[str] = []     # ["简约", "舒适", "显瘦", ...]
    style_tags: List[str] = []            # ["休闲风", "极简风", ...]
    occasions: List[str] = []             # ["日常通勤", "约会聚会", ...]
    special_needs: List[str] = []         # ["遮手臂", "显高", ...]

    # 置信度（0-1），了解哪些是"猜的"哪些是用户确认的
    confidence: dict = {}

    created_at: datetime = datetime.now()
    updated_at: datetime = datetime.now()

    class Config:
        from_attributes = True
