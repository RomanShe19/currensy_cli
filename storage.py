import json
import os
from datetime import datetime, timedelta


def save_to_file(data: dict, path: str = "currency_rate.json"):
    """
    Сохраняет данные в JSON файл.
    
    Args:
        data: Словарь с данными для сохранения
        path: Путь к файлу для сохранения
    
    Raises:
        Exception: При ошибке записи файла
    """
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
    except IOError as e:
        raise Exception(f"Ошибка записи файла {path}: {str(e)}")
    except Exception as e:
        raise Exception(f"Неожиданная ошибка при сохранении файла: {str(e)}")


def read_from_file(path: str = "currency_rate.json"):
    """
    Читает данные из JSON файла.
    
    Args:
        path: Путь к файлу для чтения
    
    Returns:
        dict: Словарь с данными из файла
    
    Raises:
        FileNotFoundError: Если файл не найден
        Exception: При ошибке чтения или парсинга файла
    """
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл {path} не найден")
    except json.JSONDecodeError:
        raise Exception(f"Ошибка: файл {path} поврежден или содержит некорректные данные.")
    except Exception as e:
        raise Exception(f"Ошибка при чтении файла {path}: {str(e)}")


def is_file_old(file_path: str, hours: int = 24) -> bool:
    """
    Проверяет, старше ли файл указанного количества часов.
    
    Args:
        file_path: Путь к файлу
        hours: Количество часов для проверки (по умолчанию 24)
    
    Returns:
        bool: True если файл старше указанного времени или не существует, False иначе
    """
    if not os.path.exists(file_path):
        return True
    
    try:
        file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
        time_threshold = datetime.now() - timedelta(hours=hours)
        return file_time < time_threshold
    except Exception:
        return True

