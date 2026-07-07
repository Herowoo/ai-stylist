"""用户及用户画像模型"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class User(Base):
    """用户表"""
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # 认证
    email = Column(String(255), unique=True, nullable=True, index=True)    # 邮箱（可选作为登录名）
    phone = Column(String(20), unique=True, nullable=True)                   # 手机号
    nickname = Column(String(50), nullable=True)                             # 昵称
    hashed_password = Column(String(255), nullable=False)                    # bcrypt 哈希

    # 基本个人信息（用户主动提供）
    gender = Column(String(10), nullable=True)            # male / female / other
    age = Column(Integer, nullable=True)

    # 照片
    avatar_url = Column(String(512), nullable=True)       # 原始照片存储路径

    # 关系
    style_profile = relationship("UserStyleProfile", uselist=False, back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id})>"


class UserStyleProfile(Base):
    """用户画像表（每个用户一条，逐步完善）"""
    __tablename__ = "user_style_profiles"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # AI 自动提取
    face_shape = Column(String(20), nullable=True)          # round/oval/square/heart/diamond
    face_shape_confidence = Column(Integer, default=0)      # 0-100
    skin_tone = Column(String(10), nullable=True)           # warm/cool/neutral
    skin_tone_hex = Column(String(7), nullable=True)        # e.g. #F5D0B5
    skin_tone_confidence = Column(Integer, default=0)
    body_type = Column(String(30), nullable=True)           # pear/apple/hourglass/rectangle/inverted_triangle
    body_type_confidence = Column(Integer, default=0)
    estimated_age_range = Column(String(10), nullable=True) # e.g. "25-30"
    hair_color_hex = Column(String(7), nullable=True)

    # 用户主动提供（JSON 数组）
    personality_tags = Column(JSON, default=list)           # ["开朗活泼", "文静内敛", ...]
    style_preferences = Column(JSON, default=list)          # ["简约", "舒适", "显瘦", ...]
    style_tags = Column(JSON, default=list)                 # ["休闲风", "极简风", ...]
    occasions = Column(JSON, default=list)                  # ["日常通勤", "约会聚会", ...]
    special_needs = Column(JSON, default=list)              # ["遮手臂", "显高", ...]

    # 关系
    user = relationship("User", back_populates="style_profile")

    def __repr__(self):
        return f"<UserStyleProfile(user_id={self.user_id})>"
