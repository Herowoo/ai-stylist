"""AI 图像生成任务

TODO: 集成以下模型：
  1. HairFastGAN / REHair — 发型迁移
  2. OOTDiffusion / FitDiT — 穿搭试穿
  3. 组合管线：发型→穿搭 或 穿搭→发型
"""

from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, max_retries=3)
def generate_tryon(self, task_id: str, photo_path: str, hair_asset_id: str = None, outfit_asset_id: str = None):
    """AI 生成任务：根据用户选择的素材生成效果图"""
    # 1. 下载用户照片
    # 2. 下载素材参考图
    # 3. 调用 AI 模型生成
    # 4. 保存结果到存储
    # 5. 更新任务状态

    self.update_state(state="PROGRESS", meta={"progress": 10})
    # ... 模型调用 ...
    self.update_state(state="SUCCESS", meta={"progress": 100})

    return {
        "task_id": task_id,
        "result_url": "storage://result.jpg",
    }
