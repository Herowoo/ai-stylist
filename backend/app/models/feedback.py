"""用户反馈记录模型 — 用于推荐优化闭环"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey
from app.core.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class RecommendationLog(Base):
    """推荐日志表：记录每一次推荐→用户行为→反馈"""
    __tablename__ = "recommendation_logs"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # 关联
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    asset_id = Column(String(36), nullable=False, index=True)
    asset_type = Column(String(10), nullable=False)          # hair / outfit

    # 推荐时信息
    recommended_score = Column(Float, nullable=True)         # 推荐时的综合评分
    recommended_rank = Column(Integer, nullable=True)        # 推荐时的排序位置

    # 用户行为
    action = Column(String(20), nullable=False)              # select / like / dislike / save / rate
    user_rating = Column(Integer, nullable=True)             # 1-5 评分

    # 目标素材最终是否展示给用户并确认生成
    is_generated = Column(Integer, default=0)                # 0=未生成 1=已生成

    def __repr__(self):
        return f"<RecommendationLog(user={self.user_id}, asset={self.asset_id}, action={self.action})>"
