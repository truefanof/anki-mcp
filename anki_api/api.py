import json
import asyncio
from typing import List, Optional, Dict, Any
import aiohttp
from utils import get_logger

logger = get_logger("anki_api")


def request(action: str, **params) -> Dict[str, Any]:
    """Вспомогательная функция для формирования JSON-запроса."""
    return {'action': action, 'params': params, 'version': 6}


async def invoke(action: str, **params) -> Any:
    """
    Асинхронно отправляет запрос к Anki-Connect API.
    Вызывает исключение при ошибке.
    """
    request_json = json.dumps(request(action, **params)).encode('utf-8')

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post('http://127.0.0.1:8765', data=request_json, timeout=5) as response:
                response.raise_for_status()  # Вызовет исключение для статусов 4xx/5xx

                response_data = await response.json()

                if response_data.get('error') is not None:
                    raise Exception(response_data['error'])

                return response_data.get('result')

    except aiohttp.ClientConnectorError:
        logger.exception("Не удалось подключиться к Anki-Connect. Убедитесь, что Anki запущен.")
        raise
    except asyncio.TimeoutError:
        logger.exception("Превышен тайм-аут ожидания ответа от Anki-Connect.")
        raise


async def get_all_deck_names() -> Optional[List[str]]:
    """
    Асинхронно получает список всех колод пользователя.

    Returns:
        Список названий колод или None в случае ошибки.
    """
    try:
        deck_names = await invoke('deckNames')
        logger.info("Выведен список всех колод пользователя")
        return deck_names
    except Exception:
        logger.exception("Произошла ошибка при получении списка колод.")
        return None

async def get_all_model_names() -> Optional[List[str]]:
    """
    Асинхронно получает список всех типов заметок (моделей) пользователя.

    Returns:
        Список названий моделей или None в случае ошибки.
    """
    try:
        model_names = await invoke('modelNames')
        logger.info("Выведен список всех моделей (типов заметок) пользователя.")
        return model_names
    except Exception:
        logger.exception("Произошла ошибка при получении списка моделей.")
        return None


async def create_card(deck_name: str, model_name: str, fields: Dict[str, str]) -> Optional[int]:
    """
    Асинхронно создает новую карточку с указанными параметрами.

    Args:
        deck_name: Название колоды.
        model_name: Название типа заметки (модели).
        fields: Словарь с полями и их значениями.

    Returns:
        ID созданной заметки или None при ошибке.
    """
    note_params = {
        "note": {
            "deckName": deck_name,
            "modelName": model_name,
            "fields": fields,
            "tags": ["created_by_python_script"]
        }
    }

    try:
        note_id = await invoke('addNote', **note_params)
        logger.info(f"Успешно создана заметка с ID: {note_id} в колоде '{deck_name}'.")
        return note_id
    except Exception:
        logger.exception(f"Не удалось создать карточку в колоде '{deck_name}' с моделью '{model_name}'.")
        return None


# --- Асинхронный пример использования ---
async def main():
    # 1. Получаем список колод и выводим его
    all_decks = await get_all_deck_names()

    if all_decks:
        print("Найдены следующие колоды:")
        for deck in all_decks:
            print(f"- {deck}")
    else:
        print("Не удалось получить список колод. Проверьте логи для деталей.")
        return

    all_models = await get_all_model_names()
    if all_models:
        print("\n--- Доступные типы заметок (модели) ---")
        for model in all_models:
            print(f"- {model}")
    else:
        print("Не удалось получить список моделей. Проверьте логи.")
        return

    DECK_TO_USE = "test1"
    MODEL_TO_USE = "Простая (с вводом ответа)"
    CARD_FIELDS = {
        "Front": "Столица Японии?",
        "Back": "Токио"
    }
    new_note_id = await create_card(
        deck_name=DECK_TO_USE,
        model_name=MODEL_TO_USE,
        fields=CARD_FIELDS
    )

    if new_note_id:
        print(f"Задача выполнена. ID новой заметки: {new_note_id}")
    else:
        print("Не удалось создать карточку. Проверьте логи для деталей.")

if __name__ == '__main__':
    asyncio.run(main())