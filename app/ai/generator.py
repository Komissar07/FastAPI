"""Интеграция с AI для генерации контента постов.

Модуль обращается к API OpenAI (через клиент openai.OpenAI) и формирует
ответ в виде схемы GenerateResponse.
"""

from openai import OpenAI

from app.config import settings
from app.schemas.generate import GenerateResponse
from app.utils.logging import get_logger

logger = get_logger(__name__)


def ai_generate_post(title: str, summary: str) -> GenerateResponse:
    """Сгенерировать пост и заголовок на основе title и summary.

    Args:
        title (str): Оригинальный заголовок новости.
        summary (str): Краткое содержание новости.

    Returns:
        GenerateResponse: Объект со сгенерированными полями original_title, new_title и generated_post.

    Raises:
        ValueError: Если title и summary пусты.
        Exception: Пробрасывает ошибки клиента OpenAI при неудаче запроса.
    """
    if not title.strip() + summary.strip():
        raise ValueError("Title или summary обязательны")

    prompt = (
        f"Сделай яркий, лаконичный и интересный пост для Telegram-канала на основе новости.\n"
        f"Заголовок новости: {title}\n"
        f"Краткое содержание: {summary}\n\n"
        "Требования:\n"
        "Заголовок должен быть кратким и информативным\n"
        "Основной текст должен содержать 5-7 предложений максимум\n"
        "Добавь 2–4 релевантных emoji\n"
        "Стиль живой, как у хорошего Telegram-канала\n"
        "Не используй слова «дорогие друзья» и «новость дня»\n"
        "Не используй * и #\n"
        "Отдели заголовок от текста символом «---»"
    )

    try:
        with OpenAI(api_key=settings.ai_api_key, base_url=settings.ai_url) as client:
            response = client.responses.create(
                model="gpt-4o-mini",
                input=prompt,
            )

            generated_text = response.output[0].content[0].text
            print(generated_text)
            lines = generated_text.strip().split("---", 1)
            print(lines)
            new_title = lines[0].strip() if lines else title
            post_text = lines[1].strip() if len(lines) > 1 else generated_text

            logger.info(f"AI успешно сгенерировал пост для: {title[:50]}...")

            return GenerateResponse(
                original_title=title,
                new_title=new_title,
                generated_post=post_text,
            )


    except Exception:
        logger.exception("Неизвестная ошибка при генерации AI")
        raise


if __name__ == "__main__":
    params = {
        "title": "Фреймворк FastAPI выходит на лидирующие позиции",
        "summary": "Фреймворк FastAPI стремительно выходит на лидирующие позиции среди инструментов для разработки веб-приложений на Python."
    }
    print(ai_generate_post(**params))
