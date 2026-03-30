"""API для управления Telegram-источниками (CRUD).

Эндпоинты оперируют ключами в Redis с префиксом `tg_sources:`.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from starlette.concurrency import run_in_threadpool

from app.dependencies import get_redis
from app.redis_sync import get_sync_redis
from app.schemas.tg_sources import TgSourceCreate, TgSourceOut, TgSourceUpdate
from app.services.source_service import get_all_tg_sources
from app.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="/tg_sources",
    tags=["tg_sources"],
    responses={404: {"description": "Tg source not found"}},
)


@router.get("/", response_model=list[TgSourceOut])
async def list_sources(
        skip: int = Query(0, ge=0),
        limit: int = Query(50, ge=1, le=500),
        redis=Depends(get_sync_redis),
):
    """Получить список всех источников TG-каналов"""
    logger.debug(f"Запрос списка источников: skip={skip}, limit={limit}")

    try:
        all_sources = await run_in_threadpool(
            get_all_tg_sources, redis
        )
        return all_sources[skip: skip + limit]

    except Exception:
        logger.exception("Ошибка при получении списка источников")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while fetching site sources",
        )


@router.get("/{name}", response_model=TgSourceOut)
async def get_source(name: str, redis=Depends(get_redis)):
    """Получить один источник TG-канала по имени"""
    key = f"tg_sources:{name}"
    exists = await redis.exists(key)
    if not exists:
        raise HTTPException(404, "Source not found")

    data = await redis.hgetall(key)
    name_s = data.get("name")
    if not name_s:
        raise HTTPException(500, "Invalid source data in Redis")

    return TgSourceOut(
        name=name_s,
    )


@router.post("/", response_model=TgSourceOut, status_code=201)
async def create_source(data: TgSourceCreate, redis=Depends(get_redis)):
    key = f"tg_sources:{data.name}"
    if await redis.exists(key):
        raise HTTPException(409, f"Source '{data.name}' already exists")

    try:
        await redis.hset(key, mapping={"name": data.name})
        return TgSourceOut(name=data.name)

    except Exception:
        logger.exception(f"Ошибка при создании источника {data.name}")
        raise HTTPException(500, "Failed to create site source")


@router.patch("/{name}", response_model=TgSourceOut)
async def update_source(name: str, data: TgSourceUpdate, redis=Depends(get_redis)):
    key = f"tg_sources:{name}"
    if not await redis.exists(key):
        raise HTTPException(404, "Source not found")

    current = await redis.hgetall(key)
    current_name = current.get("name")
    if not current_name:
        raise HTTPException(500, "Invalid source data in Redis")

    new_name = data.name.strip() if data.name else current_name

    if new_name != name and await redis.exists(f"tg_sources:{new_name}"):
        raise HTTPException(409, f"Source '{new_name}' already exists")

    try:
        if new_name != name:
            await redis.delete(key)
            key = f"tg_sources:{new_name}"

        await redis.hset(key, mapping={"name": new_name})
        return TgSourceOut(name=new_name)

    except Exception:
        logger.exception(f"Ошибка при обновлении источника {name} → {new_name}")
        raise HTTPException(500, "Failed to update site source")


@router.delete("/{name}", status_code=204)
async def delete_source(name: str, redis=Depends(get_redis)):
    key = f"tg_sources:{name}"
    removed = await redis.delete(key)
    if removed == 0:
        raise HTTPException(404, "Source not found")

    logger.info(f"Источник TG-канала удалён: {name}")
    return None
