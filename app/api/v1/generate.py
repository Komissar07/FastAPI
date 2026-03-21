from fastapi import APIRouter, HTTPException, status
from starlette.concurrency import run_in_threadpool

from app.schemas.generate import GenerateRequest, GenerateResponse
from app.ai.generator import ai_generate_post
from app.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/generate", tags=["generate"])


@router.post("/", response_model=GenerateResponse, status_code=200)
async def manual_generate(request: GenerateRequest):
    """
    Ручная генерация поста через AI (для тестов и отладки)
    """
    logger.info(f"Ручная генерация запрошена: {request.title[:80]}...")

    try:
        result: GenerateResponse = await run_in_threadpool(
            ai_generate_post,
            request.title,
            request.summary,
        )

        return result


    except Exception as e:
        logger.exception("Ошибка ручной генерации")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI generation failed: {str(e)}",
        )
