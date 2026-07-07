"""
数据库初始化 + 种子数据插入脚本

用法: source .venv/Scripts/activate && python seed_data.py
"""

import json
import uuid
import datetime

from app.core.database import engine, Base, async_session_factory
from app.models import HairAsset, OutfitAsset


async def create_tables():
    """建表"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Tables created OK")


async def seed_hair_assets():
    """插入发型素材"""
    now = datetime.datetime.utcnow()
    items = [
        ("微卷锁骨发", "medium", "female",
         ["卷发", "棕色", "显脸小", "温柔"],
         ["round", "oval"], ["warm", "neutral"]),
        ("利落短发", "short", "female",
         ["直发", "黑色", "清爽", "干练"],
         ["oval", "heart", "diamond"], ["warm", "cool", "neutral"]),
        ("波浪大卷", "long", "female",
         ["卷发", "棕色", "浪漫", "气质"],
         ["round", "oval", "heart"], ["warm"]),
        ("高丸子头", "short", "female",
         ["编发", "清爽", "可爱", "减龄"],
         ["round", "oval", "heart", "diamond"], ["warm", "cool", "neutral"]),
        ("直发披肩", "long", "female",
         ["直发", "黑色", "清纯", "简约"],
         ["oval", "square"], ["cool", "neutral"]),
        ("韩式微分", "medium", "male",
         ["卷发", "棕色", "时尚", "韩系"],
         ["oval", "heart", "square"], ["warm", "neutral"]),
        ("齐耳短发", "short", "female",
         ["直发", "黑色", "清爽", "个性"],
         ["oval", "diamond", "square"], ["warm", "cool", "neutral"]),
        ("法式编发", "long", "female",
         ["编发", "田园", "优雅", "精致"],
         ["round", "oval", "heart"], ["warm", "neutral"]),
        ("背头发型", "short", "male",
         ["直发", "成熟", "商务", "稳重"],
         ["oval", "square", "heart"], ["warm", "cool", "neutral"]),
        ("碎发短卷", "short", "male",
         ["卷发", "棕色", "阳光", "活力"],
         ["round", "oval", "square"], ["warm"]),
        ("长直中分", "long", "female",
         ["直发", "黑色", "女神", "气质"],
         ["oval", "square", "heart"], ["cool", "neutral"]),
        ("波波头", "medium", "female",
         ["直发", "减龄", "可爱", "简约"],
         ["round", "oval"], ["warm", "cool", "neutral"]),
        ("大背油头", "short", "male",
         ["直发", "油头", "复古", "绅士"],
         ["oval", "square"], ["warm", "cool"]),
        ("马尾辫", "long", "female",
         ["编发", "清爽", "运动", "休闲"],
         ["round", "oval", "heart", "diamond"], ["warm", "cool", "neutral"]),
        ("纹理烫", "medium", "male",
         ["卷发", "棕色", "时尚", "蓬松"],
         ["oval", "square", "heart"], ["warm", "neutral"]),
    ]

    async with async_session_factory() as session:
        for item in items:
            asset = HairAsset(
                name=item[0], category=item[1], gender=item[2],
                tags=item[3],
                compatible_face_shapes=item[4],
                compatible_skin_tones=item[5],
                thumbnail_url="/placeholder-hair.svg",
            )
            session.add(asset)
        await session.commit()
    print(f"Inserted {len(items)} hairstyles")


async def seed_outfit_assets():
    """插入穿搭素材"""
    now = datetime.datetime.utcnow()
    items = [
        ("简约白衬衫", "top", "female",
         ["简约", "百搭", "通勤"],
         ["hourglass", "rectangle", "pear"],
         ["warm", "cool", "neutral"],
         ["spring", "summer", "autumn"],
         ["casual", "minimalist"],
         ["daily", "meeting"]),
        ("休闲针织衫", "top", "female",
         ["柔软", "舒适", "秋冬"],
         ["hourglass", "rectangle", "apple"],
         ["warm", "neutral"],
         ["autumn", "winter"],
         ["casual", "sweet"],
         ["daily", "date"]),
        ("通勤西装外套", "outer", "female",
         ["干练", "正式", "职业"],
         ["hourglass", "rectangle", "inverted_triangle"],
         ["warm", "cool", "neutral"],
         ["spring", "autumn", "winter"],
         ["business", "minimalist"],
         ["meeting", "daily"]),
        ("运动卫衣", "top", "male",
         ["宽松", "舒适", "活力"],
         ["rectangle", "apple", "inverted_triangle"],
         ["warm", "cool", "neutral"],
         ["autumn", "winter"],
         ["sport", "casual"],
         ["daily", "sport"]),
        ("A字半身裙", "bottom", "female",
         ["甜美", "显瘦", "遮胯"],
         ["pear", "hourglass"],
         ["warm", "cool"],
         ["spring", "summer"],
         ["sweet", "vintage"],
         ["daily", "party", "date"]),
        ("直筒牛仔裤", "bottom", "female",
         ["百搭", "休闲", "显瘦"],
         ["hourglass", "rectangle", "pear", "apple"],
         ["warm", "cool", "neutral"],
         ["spring", "summer", "autumn", "winter"],
         ["casual", "minimalist"],
         ["daily", "sport"]),
        ("碎花连衣裙", "dress", "female",
         ["甜美", "田园", "浪漫"],
         ["hourglass", "pear"],
         ["warm", "neutral"],
         ["spring", "summer"],
         ["sweet", "vintage"],
         ["party", "date", "daily"]),
        ("短款皮夹克", "outer", "female",
         ["酷帅", "个性", "潮流"],
         ["hourglass", "rectangle"],
         ["warm", "cool", "neutral"],
         ["autumn", "spring"],
         ["street"],
         ["daily", "party"]),
        ("休闲Polo衫", "top", "male",
         ["休闲", "商务", "经典"],
         ["rectangle", "inverted_triangle"],
         ["warm", "cool", "neutral"],
         ["spring", "summer", "autumn"],
         ["casual", "business"],
         ["daily", "meeting", "sport"]),
        ("直筒休闲裤", "bottom", "male",
         ["百搭", "舒适", "通勤"],
         ["rectangle", "apple", "hourglass"],
         ["warm", "cool", "neutral"],
         ["spring", "summer", "autumn", "winter"],
         ["casual", "business"],
         ["daily", "meeting"]),
        ("牛仔夹克", "outer", "male",
         ["经典", "休闲", "潮流"],
         ["rectangle", "inverted_triangle"],
         ["warm", "cool", "neutral"],
         ["spring", "autumn"],
         ["casual", "street"],
         ["daily", "party"]),
        ("纯棉T恤", "top", "male",
         ["简约", "百搭", "舒适"],
         ["rectangle", "apple", "inverted_triangle"],
         ["warm", "cool", "neutral"],
         ["spring", "summer"],
         ["casual", "minimalist", "sport"],
         ["daily", "sport"]),
        ("高腰阔腿裤", "bottom", "female",
         ["显高", "遮肉", "气质"],
         ["pear", "apple", "hourglass"],
         ["warm", "cool", "neutral"],
         ["spring", "summer", "autumn"],
         ["casual", "minimalist"],
         ["daily", "meeting"]),
        ("条纹衬衫", "top", "male",
         ["商务", "休闲", "斯文"],
         ["rectangle", "inverted_triangle"],
         ["warm", "cool", "neutral"],
         ["spring", "summer", "autumn"],
         ["business", "casual"],
         ["meeting", "daily"]),
        ("针织开衫", "outer", "female",
         ["温柔", "慵懒", "秋冬"],
         ["hourglass", "rectangle", "apple"],
         ["warm", "neutral"],
         ["autumn", "winter"],
         ["sweet", "casual"],
         ["daily", "date"]),
    ]

    async with async_session_factory() as session:
        for item in items:
            asset = OutfitAsset(
                name=item[0], category=item[1], gender=item[2],
                tags=item[3],
                compatible_body_types=item[4],
                compatible_skin_tones=item[5],
                season_tags=item[6],
                style_tags=item[7],
                occasion_tags=item[8],
                thumbnail_url="/placeholder-outfit.svg",
            )
            session.add(asset)
        await session.commit()
    print(f"Inserted {len(items)} outfits")


async def verify():
    """验证数据"""
    from sqlalchemy import select
    async with async_session_factory() as session:
        result = await session.execute(select(HairAsset))
        hairs = result.scalars().all()
        print(f"\nHairstyles in DB: {len(hairs)}")
        for h in hairs[:5]:
            print(f"  - {h.name} | face={h.compatible_face_shapes}")

        result = await session.execute(select(OutfitAsset))
        outfits = result.scalars().all()
        print(f"Outfits in DB: {len(outfits)}")
        for o in outfits[:5]:
            print(f"  - {o.name} | styles={o.style_tags} | occasions={o.occasion_tags}")


async def main():
    import asyncio
    # 先删旧库文件确保干净
    import os
    db_path = "ai_stylist.db"
    if os.path.exists(db_path):
        os.remove(db_path)
        print("Removed old database file")

    await create_tables()
    await seed_hair_assets()
    await seed_outfit_assets()
    await verify()
    print("\nSeed data complete!")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
