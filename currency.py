import requests
import json
import os
from datetime import datetime, timedelta


def get_currency_rates(base: str) -> dict:
    """
    Получает курсы валют относительно базовой валюты.
    
    Args:
        base: Код базовой валюты (например, USD)
    
    Returns:
        dict: Словарь с данными о курсах валют
    
    Raises:
        Exception: При ошибке запроса или неверном статусе ответа
    """
    url = f"https://open.er-api.com/v6/latest/{base}"
    
    try:
        response = requests.get(url)
        
        if response.status_code != 200:
            raise Exception(f"Ошибка API: получен статус код {response.status_code}. Проверьте корректность кода валюты '{base}'.")
        
        data = response.json()
        
        if data.get("result") == "error":
            error_message = data.get("error-type", "Неизвестная ошибка")
            raise Exception(f"Ошибка API: {error_message}")
        
        return data
    
    except requests.exceptions.RequestException as e:
        raise Exception(f"Ошибка сети при запросе к API: {e}")
    except json.JSONDecodeError as e:
        raise Exception(f"Ошибка парсинга ответа API: {e}")


def save_to_file(data: dict, path: str = "currency_rate.json"):
    """
    Сохраняет данные в JSON файл.
    
    Args:
        data: Словарь с данными для сохранения
        path: Путь к файлу для сохранения
    """
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def read_from_file(path: str = "currency_rate.json"):
    """
    Читает данные из JSON файла.
    
    Args:
        path: Путь к файлу для чтения
    
    Returns:
        dict: Словарь с данными из файла
    
    Raises:
        FileNotFoundError: Если файл не найден
        json.JSONDecodeError: Если файл поврежден
    """
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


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
    
    file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
    time_threshold = datetime.now() - timedelta(hours=hours)
    
    return file_time < time_threshold


def get_rates_for_currencies(base: str, target_currencies: list) -> dict:
    """
    Получает курсы указанных валют относительно базовой.
    
    Args:
        base: Базовая валюта
        target_currencies: Список целевых валют (например, ["RUB", "EUR", "GBP"])
    
    Returns:
        dict: Словарь с курсами {валюта: курс}
    """
    rates_data = get_currency_rates(base)
    
    if "rates" not in rates_data:
        raise Exception("В ответе API отсутствует поле 'rates'")
    
    rates = rates_data["rates"]
    result = {}
    
    for currency in target_currencies:
        if currency.upper() in rates:
            result[currency.upper()] = rates[currency.upper()]
        else:
            result[currency.upper()] = None
    
    return result


def main():
    """Мини-CLI для работы с курсами валют."""
    file_path = "currency_rate.json"
    target_currencies = ["RUB", "EUR", "GBP"]
    
    print("=" * 60)
    print("Конвертер валют - получение курсов")
    print("=" * 60)
    
    base = input("\nВведите базовую валюту (например, USD): ").strip().upper()
    
    if not base:
        print("Ошибка: код валюты не может быть пустым!")
        return
    
    try:
        # Проверяем, нужно ли обновлять данные
        if is_file_old(file_path):
            print(f"\nФайл {file_path} отсутствует или старше 24 часов. Запрашиваю данные с API...")
            rates_data = get_currency_rates(base)
            
            # Сохраняем данные с ключом базовой валюты
            file_data = {base: rates_data}
            save_to_file(file_data, file_path)
            print(f"Данные сохранены в {file_path}")
        else:
            print(f"\nИспользую кэшированные данные из {file_path} (файл свежее 24 часов)")
            file_data = read_from_file(file_path)
            
            # Проверяем, есть ли данные для этой базовой валюты в кэше
            if base not in file_data:
                print(f"В кэше нет данных для валюты {base}. Запрашиваю с API...")
                rates_data = get_currency_rates(base)
                file_data[base] = rates_data
                save_to_file(file_data, file_path)
            else:
                rates_data = file_data[base]
        
        # Получаем курсы для целевых валют
        if "rates" not in rates_data:
            raise Exception("В данных отсутствует поле 'rates'")
        
        rates = rates_data["rates"]
        
        print(f"\nКурсы валют относительно {base}:")
        print("-" * 60)
        
        for currency in target_currencies:
            currency_upper = currency.upper()
            if currency_upper in rates:
                rate = rates[currency_upper]
                print(f"  {base} → {currency_upper}: {rate:.6f}")
            else:
                print(f"  {base} → {currency_upper}: Валюта не найдена")
        
        print("-" * 60)
        
        # Выводим время последнего обновления, если доступно
        if "time_last_update_utc" in rates_data:
            print(f"\nПоследнее обновление: {rates_data['time_last_update_utc']}")
        
    except FileNotFoundError:
        print(f"Ошибка: файл {file_path} не найден")
    except json.JSONDecodeError:
        print(f"Ошибка: файл {file_path} поврежден")
    except Exception as e:
        print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()
