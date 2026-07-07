"""AI 生成路由：提交生成任务、查询进度、获取结果"""

from fastapi import APIRouter, Body, UploadFile, File
from typing import Optional, Literal

router = APIRouter()


@router.post("/tryon")
async def create_tryon_task(
    file: UploadFile = File(...),
    hair_asset_id: Optional[str] = None,
    outfit_asset_id: Optional[str] = None,
    mode: Literal["hair", "outfit", "both"] = "hair",
):
    """提交 AI 生成任务（换发型/穿搭/两者同时）"""
    # TODO: 上传照片到存储，创建 Celery 异步任务
    task_id = "task_xxxxxxxx"
    return {
        "task_id": task_id,
        "status": "pending",
        "message": "生成任务已提交",
    }


@router.get("/status/{task_id}")
async def get_generation_status(task_id: str):
    """查询生成任务进度"""
    # TODO: 查询 Celery 任务状态
    return {
        "task_id": task_id,
        "status": "processing",  # pending / processing / completed / failed
        "progress": 45,           # 0-100
    }


@router.get("/result/{task_id}")
async def get_generation_result(task_id: str):
    """获取生成结果"""
    # TODO: 从存储获取生成结果 URL
    return {
        "task_id": task_id,
        "status": "completed",
        "result_url": "https://storage.example.com/result.jpg",
        "thumbnail_url": "https://storage.example.com/thumb.jpg",
    }
