from datetime import datetime
from telethon.sync import TelegramClient
from telethon.sessions import StringSession
from app.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


# --- Функция публикации поста ---
def post_to_channel(title: str, text: str):
    with TelegramClient(StringSession(settings.tg_session), settings.tg_api_id, settings.tg_api_hash) as client:
        # Получаем сущность канала
        entity = client.get_entity(settings.tg_channel)

        # Формируем сообщение с текущим временем
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        message = f"{title}\n\n{text}\n\n🕒 {now}"

        # Отправляем сообщение в канал
        client.send_message(entity, message)
        print(f"Пост отправлен в канал {settings.tg_channel}")


if __name__ == "__main__":
    title = "Тестовый заголовок"
    text = "Это текст поста."
    post_to_channel(title, text)
