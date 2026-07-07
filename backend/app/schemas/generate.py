"""AI 生成任务相关 Pydantic Schema"""

from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime


class GenerateTaskResponse(BaseModel):
    """提交生成任务的响应"""
    task_id: str
    status: str
    message: str = ""


class TaskStatusResponse(BaseModel):
    """查询任务状态的响应"""
    task_id: str
    status: Literal["pending", "processing", "completed", "failed"]
    progress: int = 0  # 0-100


class TaskResultResponse(BaseModel):
    """获取生成结果的响应"""
    task_id: str
    status: str
    result_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
