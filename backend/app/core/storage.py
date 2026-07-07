"""文件存储抽象层 (MinIO / S3)"""

from typing import BinaryIO
from minio import Minio
from app.core.config import settings


class StorageService:
    """统一存储接口"""

    def __init__(self):
        self.client = Minio(
            endpoint=settings.STORAGE_ENDPOINT,
            access_key=settings.STORAGE_ACCESS_KEY,
            secret_key=settings.STORAGE_SECRET_KEY,
            secure=settings.STORAGE_USE_SSL,
        )
        self._ensure_buckets()

    def _ensure_buckets(self):
        for bucket in [
            settings.STORAGE_BUCKET_PHOTOS,
            settings.STORAGE_BUCKET_ASSETS,
            settings.STORAGE_BUCKET_GENERATED,
        ]:
            if not self.client.bucket_exists(bucket):
                self.client.make_bucket(bucket)

    def upload(self, bucket: str, key: str, file: BinaryIO, length: int, content_type: str = "image/jpeg"):
        return self.client.put_object(bucket, key, file, length, content_type)

    def get_url(self, bucket: str, key: str) -> str:
        return self.client.presigned_get_object(bucket, key)

    def delete(self, bucket: str, key: str):
        return self.client.remove_object(bucket, key)


storage = StorageService()
