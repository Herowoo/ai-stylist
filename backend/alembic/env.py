"""Alembic 迁移环境配置 — 支持异步引擎和所有模型"""

import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context

# Alembic 配置
config = context.config

# 日志
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ── 确保 backend 目录在 Python 路径中 ──
_backend_dir = os.path.join(os.path.dirname(__file__), "..")
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

# ── 导入所有模型以启用 autogenerate ──
from app.core.database import Base
from app.models import User, UserStyleProfile, HairAsset, OutfitAsset, RecommendationLog

_expected_tables = {"users", "user_style_profiles", "hairstyle_assets", "outfit_assets", "recommendation_logs"}
_actual_tables = set(Base.metadata.tables.keys())
assert _actual_tables == _expected_tables, (
    f"Model mismatch! Expected {_expected_tables}, got {_actual_tables}. "
    "Check app/models/__init__.py imports."
)

target_metadata = Base.metadata

# ── 数据库 URL 覆盖：优先用环境变量 DATABASE_URL ──
db_url = os.getenv("DATABASE_URL")
if db_url:
    # Alembic 需要同步 URL，把 async driver 转成 sync
    db_url = db_url.replace("+asyncpg", "").replace("+aiosqlite", "")
    config.set_main_option("sqlalchemy.url", db_url)


def run_migrations_offline() -> None:
    """离线模式（生成 SQL 脚本）"""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """在线模式（直接执行到数据库）"""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
