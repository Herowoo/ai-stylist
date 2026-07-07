"""用户管理路由：注册、登录、获取/更新用户信息"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token, get_current_user
from app.models.user import User, UserStyleProfile
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, UserInfoResponse
from app.services.user_analyzer import user_analyzer

router = APIRouter()


# ── 注册 ──
@router.post("/register", response_model=TokenResponse)
async def register(data: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """注册新用户（邮箱或手机+密码）"""
    if not data.email and not data.phone:
        raise HTTPException(status_code=400, detail="邮箱或手机号至少填一个")

    # 检查重复
    if data.email:
        result = await db.execute(select(User).where(User.email == data.email))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="该邮箱已被注册")

    # 创建用户
    user = User(
        email=data.email,
        phone=data.phone,
        nickname=data.nickname or data.email or data.phone,
        hashed_password=hash_password(data.password),
    )
    db.add(user)
    await db.flush()

    # 同时创建空画像
    profile = UserStyleProfile(user_id=user.id)
    db.add(profile)
    await db.commit()

    token = create_access_token(data={"sub": user.id})
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        nickname=user.nickname,
    )


# ── 登录 ──
@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    """用户登录（邮箱/手机 + 密码）"""
    if not data.email and not data.phone:
        raise HTTPException(status_code=400, detail="请输入邮箱或手机号")

    query = select(User)
    if data.email:
        query = query.where(User.email == data.email)
    else:
        query = query.where(User.phone == data.phone)

    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="邮箱/手机号或密码错误")

    token = create_access_token(data={"sub": user.id})
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        nickname=user.nickname,
    )


# ── 获取当前用户信息 ──
@router.get("/me", response_model=UserInfoResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """获取当前登录用户信息（需 Bearer Token）"""
    return current_user


# ── 更新用户信息 ──
@router.put("/me", response_model=UserInfoResponse)
async def update_me(data: dict, db: AsyncSession = Depends(get_db),
                    current_user: User = Depends(get_current_user)):
    """更新当前用户信息"""
    allowed_fields = {"nickname", "gender", "age"}
    for key, value in data.items():
        if key in allowed_fields and value is not None:
            setattr(current_user, key, value)
    await db.commit()
    return current_user


# ── 更新用户画像 ──
@router.put("/profile")
async def update_profile(data: dict, db: AsyncSession = Depends(get_db),
                         current_user: User = Depends(get_current_user)):
    """更新当前用户的个人画像（性格、风格等）"""
    result = await db.execute(
        select(UserStyleProfile).where(UserStyleProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        profile = UserStyleProfile(user_id=current_user.id)
        db.add(profile)

    profile_fields = {
        "face_shape", "face_shape_confidence",
        "skin_tone", "skin_tone_hex", "skin_tone_confidence",
        "body_type", "body_type_confidence",
        "estimated_age_range", "hair_color_hex",
        "personality_tags", "style_preferences", "style_tags",
        "occasions", "special_needs",
    }
    for key, value in data.items():
        if key in profile_fields and value is not None:
            setattr(profile, key, value)
    await db.commit()
    return {"message": "画像已更新"}


# ── 获取用户画像 ──
@router.get("/profile")
async def get_profile(db: AsyncSession = Depends(get_db),
                      current_user: User = Depends(get_current_user)):
    """获取当前用户的完整画像"""
    result = await db.execute(
        select(UserStyleProfile).where(UserStyleProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        return {"profile": {}}

    return {
        "profile": {
            "face_shape": profile.face_shape,
            "skin_tone": profile.skin_tone,
            "body_type": profile.body_type,
            "personality_tags": profile.personality_tags or [],
            "style_preferences": profile.style_preferences or [],
            "style_tags": profile.style_tags or [],
            "occasions": profile.occasions or [],
            "special_needs": profile.special_needs or [],
            "updated_at": profile.updated_at.isoformat() if profile.updated_at else None,
        }
    }


# ── AI 分析照片提取画像 ──
@router.post("/profile/analyze")
async def analyze_photo(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传照片，使用 MediaPipe 分析脸型、肤色等"""
    image_bytes = await file.read()

    # 调用 MediaPipe 分析服务
    result = await user_analyzer.analyze(image_bytes)

    # 保存分析结果到用户画像
    profile_result = await db.execute(
        select(UserStyleProfile).where(UserStyleProfile.user_id == current_user.id)
    )
    profile = profile_result.scalar_one_or_none()
    if not profile:
        profile = UserStyleProfile(user_id=current_user.id)
        db.add(profile)

    # 写入自动提取的画像数据
    fs = result.get("face_shape", {})
    st = result.get("skin_tone", {})
    bt = result.get("body_type", {})
    age = result.get("estimated_age_range", {})
    hc = result.get("hair_color", {})

    profile.face_shape = fs.get("shape")
    profile.face_shape_confidence = int(fs.get("confidence", 0) * 100)
    profile.skin_tone = st.get("tone")
    profile.skin_tone_hex = st.get("hex")
    profile.skin_tone_confidence = int(st.get("confidence", 0) * 100)
    profile.body_type = bt.get("type")
    profile.body_type_confidence = int(bt.get("confidence", 0) * 100)
    profile.estimated_age_range = age.get("range")
    profile.hair_color_hex = hc.get("hex")

    await db.commit()

    return result
