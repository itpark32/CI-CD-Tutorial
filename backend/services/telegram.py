import logging

import requests

from backend.config import settings

logger = logging.getLogger(__name__)


def send_telegram_notification(name: str, contact: str, comment: str) -> None:
    if not settings.telegram_enabled:
        logger.warning("Telegram notification skipped: token or chat id is not configured")
        return

    text = "\n".join(
        [
            "Новая заявка с demo-лендинга",
            f"Имя: {name}",
            f"Контакт: {contact}",
            f"Комментарий: {comment or '-'}",
            f"Окружение: {settings.app_env}",
        ]
    )

    response = requests.post(
        f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage",
        json={
            "chat_id": settings.telegram_chat_id,
            "text": text,
        },
        timeout=settings.request_timeout_seconds,
    )
    response.raise_for_status()
    logger.info("Telegram notification sent successfully")
