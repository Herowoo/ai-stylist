"""认证相关 Pydantic Schema"""

import re
from pydantic import BaseModel, Field, field_validator
from typing import Optional


class RegisterRequest(BaseModel):
    """注册请求"""
    email: Optional[str] = None
    phone: Optional[str] = None
    password: str
    nickname: Optional[str] = None

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("密码长度至少 8 位")
        if len(v) > 72:
            raise ValueError("密码长度不能超过 72 位")
        if not re.search(r"[A-Z]", v):
            raise ValueError("密码需要包含至少一个大写字母")
        if not re.search(r"[a-z]", v):
            raise ValueError("密码需要包含至少一个小写字母")
        if not re.search(r"\d", v):
            raise ValueError("密码需要包含至少一个数字")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=\[\]\\;'/~`]", v):
            raise ValueError("密码需要包含至少一个特殊字符 (!@#$% 等)")
        return v


class LoginRequest(BaseModel):
    """登录请求（邮箱或手机+密码）"""
    email: Optional[str] = None
    phone: Optional[str] = None
    password: str


class TokenResponse(BaseModel):
    """Token 响应"""
    access_token: str
    token_type: str = "bearer"
    user_id: str
    nickname: Optional[str] = None


class UserInfoResponse(BaseModel):
    """当前用户信息响应"""
    id: str
    email: Optional[str] = None
    phone: Optional[str] = None
    nickname: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    avatar_url: Optional[str] = None

    class Config:
        from_attributes = True
