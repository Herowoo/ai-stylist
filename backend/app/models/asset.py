"""素材库模型：发型素材、穿搭素材

注意：SQLAlchemy 的 Base 已经有 .metadata 属性（Table metadata），
所以自定义字段不能叫 metadata，改用 extra_metadata 或 _metadata。
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, JSON
from app.core.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class HairAsset(Base):
    """发型素材表"""
    __tablename__ = "hairstyle_assets"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # 分类标签
    category = Column(String(20), nullable=False)            # short/medium/long/bald
    gender = Column(String(10), default="female")            # male/female/unisex

    # 标签 (JSON 数组)
    tags = Column(JSON, default=list)                        # ["卷发", "棕色", "显脸小"]
    compatible_face_shapes = Column(JSON, default=list)      # ["round", "oval", "heart"]
    compatible_skin_tones = Column(JSON, default=list)       # ["warm", "cool", "neutral"]

    # 素材图片
    thumbnail_url = Column(String(512), nullable=True)
    model_ref_url = Column(String(512), nullable=True)       # 模特参考图

    # 扩展属性（列名用 extra_metadata，避免与 Base.metadata 冲突）
    extra_metadata = Column("metadata", JSON, default=dict)

    def __repr__(self):
        return f"<HairAsset(id={self.id}, name={self.name})>"


class OutfitAsset(Base):
    """穿搭素材表"""
    __tablename__ = "outfit_assets"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # 分类
    category = Column(String(20), nullable=False)            # top/bottom/dress/outer/full_body
    gender = Column(String(10), default="female")

    # 标签
    tags = Column(JSON, default=list)
    compatible_body_types = Column(JSON, default=list)       # ["pear", "hourglass", "apple", ...]
    compatible_skin_tones = Column(JSON, default=list)       # ["warm", "cool", "neutral"]
    season_tags = Column(JSON, default=list)                 # ["spring", "summer", "autumn", "winter"]
    style_tags = Column(JSON, default=list)                  # ["casual", "business", "sport", "vintage", ...]
    occasion_tags = Column(JSON, default=list)               # ["daily", "party", "meeting", ...]

    # 素材图片
    thumbnail_url = Column(String(512), nullable=True)
    model_ref_url = Column(String(512), nullable=True)

    # 扩展属性
    extra_metadata = Column("metadata", JSON, default=dict)

    def __repr__(self):
        return f"<OutfitAsset(id={self.id}, name={self.name})>"
