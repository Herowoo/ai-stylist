"""推荐引擎核心服务

多维度加权评分算法：
  score = w1×face_match + w2×skin_tone_match + w3×body_match
        + w4×style_match + w5×occasion_match + w6×personality_match
        + w7×clip_similarity
"""

from typing import Dict, List, Optional
from dataclasses import dataclass

from app.core.config import settings


@dataclass
class UserProfile:
    """推荐引擎内部使用的用户画像"""
    user_id: str
    face_shape: Optional[str] = None
    skin_tone: Optional[str] = None
    body_type: Optional[str] = None
    personality_tags: List[str] = None
    style_preferences: List[str] = None
    style_tags: List[str] = None
    occasions: List[str] = None
    special_needs: List[str] = None


@dataclass
class AssetInfo:
    """推荐引擎内部使用的素材信息"""
    asset_id: str
    name: str = ""  # 素材名称
    asset_type: str = ""  # hair / outfit
    compatible_face_shapes: List[str] = None
    compatible_skin_tones: List[str] = None
    compatible_body_types: List[str] = None
    style_tags: List[str] = None
    occasion_tags: List[str] = None
    personality_tags: List[str] = None
    embedding: Optional[List[float]] = None  # CLIP embedding


@dataclass
class ScoredItem:
    asset: AssetInfo
    score: float
    dimension_scores: Dict[str, float]


class RecommenderService:
    """推荐引擎"""

    def __init__(self):
        # 从配置加载权重
        self.weights = {
            "face_shape": settings.RECOMMEND_WEIGHT_FACE_SHAPE,
            "skin_tone": settings.RECOMMEND_WEIGHT_SKIN_TONE,
            "body_type": settings.RECOMMEND_WEIGHT_BODY_TYPE,
            "style": settings.RECOMMEND_WEIGHT_STYLE,
            "occasion": settings.RECOMMEND_WEIGHT_OCCASION,
            "personality": settings.RECOMMEND_WEIGHT_PERSONALITY,
            "clip": settings.RECOMMEND_WEIGHT_CLIP,
        }

    async def recommend(
        self,
        profile: UserProfile,
        candidates: List[AssetInfo],
        top_n: int = 20,
        exclude_ids: List[str] = None,
    ) -> List[ScoredItem]:
        """对候选素材评分并返回 Top-N"""
        exclude = set(exclude_ids or [])
        scored = []

        for asset in candidates:
            if asset.asset_id in exclude:
                continue
            s = self._score_asset(profile, asset)
            scored.append(s)

        scored.sort(key=lambda x: x.score, reverse=True)
        return scored[:top_n]

    def _score_asset(self, profile: UserProfile, asset: AssetInfo) -> ScoredItem:
        """计算单个素材的加权总分"""
        dim_scores = {}

        dim_scores["face_shape"] = self._score_face_shape(profile, asset)
        dim_scores["skin_tone"] = self._score_skin_tone(profile, asset)
        dim_scores["body_type"] = self._score_body_type(profile, asset)
        dim_scores["style"] = self._score_style(profile, asset)
        dim_scores["occasion"] = self._score_occasion(profile, asset)
        dim_scores["personality"] = self._score_personality(profile, asset)
        dim_scores["clip"] = self._score_clip(profile, asset)

        total = sum(
            dim_scores[k] * self.weights[k]
            for k in dim_scores
        )
        return ScoredItem(asset=asset, score=total, dimension_scores=dim_scores)

    def _score_face_shape(self, profile: UserProfile, asset: AssetInfo) -> float:
        """脸型适配度评分"""
        if not profile.face_shape or not asset.compatible_face_shapes:
            return 0.5  # 中性默认值
        return 1.0 if profile.face_shape in asset.compatible_face_shapes else 0.2

    def _score_skin_tone(self, profile: UserProfile, asset: AssetInfo) -> float:
        """肤色适配度评分"""
        if not profile.skin_tone or not asset.compatible_skin_tones:
            return 0.5
        return 1.0 if profile.skin_tone in asset.compatible_skin_tones else 0.3

    def _score_body_type(self, profile: UserProfile, asset: AssetInfo) -> float:
        """身材适配度评分"""
        if not profile.body_type or not asset.compatible_body_types:
            return 0.5
        return 1.0 if profile.body_type in asset.compatible_body_types else 0.2

    def _score_style(self, profile: UserProfile, asset: AssetInfo) -> float:
        """风格匹配度评分（用户偏好的穿搭风格 vs 素材标签）"""
        if not profile.style_tags or not asset.style_tags:
            return 0.5
        profile_set = set(t.lower() for t in profile.style_tags)
        asset_set = set(t.lower() for t in asset.style_tags)
        overlap = profile_set & asset_set
        if not overlap:
            return 0.1
        return len(overlap) / max(len(profile_set), 1)

    def _score_occasion(self, profile: UserProfile, asset: AssetInfo) -> float:
        """场合匹配度评分"""
        if not profile.occasions or not asset.occasion_tags:
            return 0.5
        profile_set = set(t.lower() for t in profile.occasions)
        asset_set = set(t.lower() for t in asset.occasion_tags)
        overlap = profile_set & asset_set
        return len(overlap) / max(len(profile_set), 1) if overlap else 0.2

    def _score_personality(self, profile: UserProfile, asset: AssetInfo) -> float:
        """性格匹配度评分"""
        if not profile.personality_tags or not asset.personality_tags:
            return 0.5
        profile_set = set(t.lower() for t in profile.personality_tags)
        asset_set = set(t.lower() for t in asset.personality_tags)
        overlap = profile_set & asset_set
        return len(overlap) / max(len(profile_set), 1) if overlap else 0.3

    def _score_clip(self, profile: UserProfile, asset: AssetInfo) -> float:
        """CLIP 视觉语义相似度（照片气质 vs 素材效果）"""
        # TODO: 集成 CLIP 模型计算嵌入向量相似度
        return 0.5


recommender = RecommenderService()
