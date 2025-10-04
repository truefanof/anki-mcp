from pathlib import Path
from datetime import datetime
import logging
from logging import FileHandler, Formatter

def get_logger(name: str) -> logging.Logger:
    """
    Создаёт и возвращает настроенный logger с именем `name`.
    Структура каталогов: ./logs/DD_MM_YY/<name>/all.log
                                       /exceptions.log

    all.log        - level DEBUG и выше
    exceptions.log - level ERROR и выше (logger.exception() пишет на уровне ERROR)
    """
    # корень проекта — текущая рабочая директория (можно заменить на другой путь при необходимости)
    project_root = Path.cwd()

    # создаём нужные папки
    logs_root = project_root / "logs"
    try:
        logs_root.mkdir(parents=True, exist_ok=True)
    except Exception:
        # на случай редких R/O ситуаций — пробуем создать безопасно
        pass

    date_folder = datetime.now().strftime("%d_%m_%y")
    dated_path = logs_root / date_folder
    dated_path.mkdir(parents=True, exist_ok=True)

    logger_folder = dated_path / name
    logger_folder.mkdir(parents=True, exist_ok=True)

    all_log_path = logger_folder / "all.log"
    exc_log_path = logger_folder / "exceptions.log"

    logger = logging.getLogger(name)

    # если уже сконфигурирован нашим кодом — вернуть как есть (чтобы не дублировать хендлеры)
    if getattr(logger, "_is_configured_by_get_logger", False):
        return logger

    logger.setLevel(logging.DEBUG)  # глобальный уровень логгера — DEBUG (чтобы все хендлеры могли фильтровать сами)

    # форматтер
    formatter = Formatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s", "%Y-%m-%d %H:%M:%S")

    # хендлер для всех логов (DEBUG+)
    fh_all = FileHandler(all_log_path, encoding="utf-8")
    fh_all.setLevel(logging.DEBUG)
    fh_all.setFormatter(formatter)

    # хендлер для ошибок/исключений (ERROR+). В logging нет уровня "EXCEPTION" — используем ERROR.
    fh_exc = FileHandler(exc_log_path, encoding="utf-8")
    fh_exc.setLevel(logging.ERROR)
    fh_exc.setFormatter(formatter)

    # добавляем хендлеры
    logger.addHandler(fh_all)
    logger.addHandler(fh_exc)

    # чтобы логи не дублировались вверх по дереву логгеров
    logger.propagate = False

    # пометка, что конфигурирование произведено (чтобы повторные вызовы не добавляли хендлеры)
    setattr(logger, "_is_configured_by_get_logger", True)

    return logger
