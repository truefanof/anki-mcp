from typing import List, Optional
from mcp.server.fastmcp import FastMCP
from anki_api import get_all_deck_names, create_card
from utils import get_logger

logger = get_logger("mcp_server")

mcp = FastMCP(
    "AnkiConnect",
)


@mcp.tool()
async def list_decks() -> Optional[List[str]]:
    """
    Получает список названий всех колод в Anki.
    Возвращает список названий или None в случае ошибки.
    """
    try:
        logger.info("Запрос на получение списка колод Anki...")
        deck_names = await get_all_deck_names()
        if deck_names is not None:
            logger.info(f"Успешно получено {len(deck_names)} колод.")
        else:
            logger.warning("Не удалось получить список колод (get_all_deck_names вернул None).")
        return deck_names
    except Exception as e:
        logger.exception(f"Критическая ошибка в инструменте list_decks: {e}", exc_info=True)
        return None


@mcp.tool()
async def add_note(deck_name: str, model_name: str, front: str, back: str) -> Optional[int]:
    """
    Создает новую заметку (карточку) в Anki с указанными параметрами.

    Args:
        deck_name: Название колоды, в которую нужно добавить карточку.
        model_name: Название модели (типа заметки), которую нужно использовать.
        front: Текст для лицевой стороны карточки.
        back: Текст для оборотной стороны карточки.
    """
    try:
        logger.info(f"Попытка создать карточку в колоде '{deck_name}' с моделью '{model_name}'...")
        logger.debug(f"Содержимое: Front='{front}', Back='{back}'")

        # Формируем словарь `fields` из аргументов
        card_fields = {
            "Front": front,
            "Back": back
        }

        # Вызываем API-функцию с динамическими параметрами
        note_id = await create_card(
            deck_name=deck_name,
            model_name=model_name,
            fields=card_fields
        )

        if note_id is not None:
            logger.info(f"Карточка успешно создана с ID: {note_id} в колоде '{deck_name}'.")
        else:
            logger.exception(f"Не удалось создать карточку в колоде '{deck_name}' (create_card вернул None).")

        return note_id

    except Exception as e:
        logger.error(f"Критическая ошибка в инструменте add_note: {e}", exc_info=True)
        return None


def main():
    logger.info('start mcp_server')
    mcp.run(transport='stdio')
    logger.info('Server started.')


if __name__ == "__main__":
    main()
