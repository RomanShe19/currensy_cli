import os
from api_client import get_currency_rates
from storage import save_to_file, read_from_file, is_file_old


def get_available_currencies(file_path: str = "currency_rate.json") -> list:
    """
    Получает список всех доступных валют из файла или API.
    
    Args:
        file_path: Путь к файлу с курсами
    
    Returns:
        list: Список кодов валют
    """
    currencies = set()
    
    # Пытаемся прочитать из файла
    if os.path.exists(file_path):
        try:
            file_data = read_from_file(file_path)
            for base_currency, currency_data in file_data.items():
                if isinstance(currency_data, dict) and "rates" in currency_data:
                    currencies.update(currency_data["rates"].keys())
        except Exception:
            pass
    
    # Если файл пуст или не существует, запрашиваем с API
    if not currencies:
        try:
            # Используем USD как базовую для получения списка всех валют
            data = get_currency_rates("USD")
            if "rates" in data:
                currencies.update(data["rates"].keys())
        except Exception:
            pass
    
    return sorted(currencies)


def validate_currency(currency_code: str, available_currencies: list):
    """
    Валидирует код валюты.
    
    Args:
        currency_code: Код валюты для проверки
        available_currencies: Список доступных валют
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if not currency_code:
        return False, "Код валюты не может быть пустым."
    
    currency_upper = currency_code.upper()
    
    if currency_upper not in available_currencies:
        currencies_str = ", ".join(available_currencies[:20])
        if len(available_currencies) > 20:
            currencies_str += f" ... (всего {len(available_currencies)} валют)"
        return False, f"Валюта '{currency_code}' не найдена. Доступные валюты: {currencies_str}"
    
    return True, ""


def get_conversion_rates(base: str, file_path: str = "currency_rate.json") -> dict:
    """
    Получает курсы конвертации для базовой валюты (из кэша или API).
    
    Args:
        base: Базовая валюта
        file_path: Путь к файлу с кэшем
    
    Returns:
        dict: Словарь с курсами (conversion_rates)
    """
    # Проверяем, нужно ли обновлять данные
    if is_file_old(file_path):
        # Файл старый или не существует - запрашиваем с API
        rates_data = get_currency_rates(base)
        
        # Сохраняем в файл
        if os.path.exists(file_path):
            try:
                file_data = read_from_file(file_path)
            except Exception:
                file_data = {}
        else:
            file_data = {}
        
        file_data[base] = rates_data
        save_to_file(file_data, file_path)
        
        if "rates" in rates_data:
            return rates_data["rates"]
        else:
            raise Exception("В ответе API отсутствует поле 'rates'")
    else:
        # Файл свежий - читаем из кэша
        try:
            file_data = read_from_file(file_path)
            
            if base not in file_data:
                # В кэше нет данных для этой валюты - запрашиваем с API
                rates_data = get_currency_rates(base)
                file_data[base] = rates_data
                save_to_file(file_data, file_path)
                
                if "rates" in rates_data:
                    return rates_data["rates"]
                else:
                    raise Exception("В ответе API отсутствует поле 'rates'")
            else:
                rates_data = file_data[base]
                if "rates" in rates_data:
                    return rates_data["rates"]
                else:
                    raise Exception("В кэше отсутствует поле 'rates'")
        except FileNotFoundError:
            # Файл не найден - запрашиваем с API
            rates_data = get_currency_rates(base)
            file_data = {base: rates_data}
            save_to_file(file_data, file_path)
            
            if "rates" in rates_data:
                return rates_data["rates"]
            else:
                raise Exception("В ответе API отсутствует поле 'rates'")


def convert_currency_amount(from_currency: str, to_currency: str, amount: float, file_path: str = "currency_rate.json") -> float:
    """
    Конвертирует сумму из одной валюты в другую.
    
    Args:
        from_currency: Исходная валюта
        to_currency: Целевая валюта
        amount: Сумма для конвертации
        file_path: Путь к файлу с курсами
    
    Returns:
        float: Конвертированная сумма с точностью до 4 знаков после запятой
    """
    if from_currency.upper() == to_currency.upper():
        return round(amount, 4)
    
    # Получаем курсы для исходной валюты
    conversion_rates = get_conversion_rates(from_currency, file_path)
    
    if to_currency.upper() not in conversion_rates:
        raise Exception(f"Курс для валюты '{to_currency}' не найден относительно '{from_currency}'")
    
    rate = conversion_rates[to_currency.upper()]
    result = amount * rate
    
    return round(result, 4)


def show_rates(base: str, target_currencies: list, file_path: str = "currency_rate.json"):
    """
    Показывает курсы указанных валют относительно базовой.
    
    Args:
        base: Базовая валюта
        target_currencies: Список целевых валют
        file_path: Путь к файлу с курсами
    """
    conversion_rates = get_conversion_rates(base, file_path)
    
    print(f"\nКурсы валют относительно {base}:")
    print("-" * 60)
    
    for currency in target_currencies:
        currency_upper = currency.upper()
        if currency_upper in conversion_rates:
            rate = conversion_rates[currency_upper]
            print(f"  {base} → {currency_upper}: {rate:.6f}")
        else:
            print(f"  {base} → {currency_upper}: Валюта не найдена")
    
    print("-" * 60)


def main():
    """Главная функция CLI интерфейса."""
    file_path = "currency_rate.json"
    target_currencies = ["RUB", "EUR", "GBP"]
    
    print("=" * 70)
    print(" " * 20 + "Конвертер валют")
    print("=" * 70)
    
    # Получаем список доступных валют для валидации
    try:
        available_currencies = get_available_currencies(file_path)
    except Exception as e:
        print(f"Предупреждение: не удалось загрузить список валют: {e}")
        available_currencies = []
    
    while True:
        print("\nВыберите действие:")
        print("1 — Показать курсы валют")
        print("2 — Конвертировать сумму")
        print("3 — Показать доступные валюты")
        print("0 — Выход")
        
        choice = input("\nВаш выбор: ").strip()
        
        if choice == '1':
            base = input("\nВведите базовую валюту (например, USD): ").strip().upper()
            
            if not base:
                print("Ошибка: код валюты не может быть пустым!")
                continue
            
            # Валидация
            is_valid, error_msg = validate_currency(base, available_currencies)
            if not is_valid:
                print(f"Ошибка: {error_msg}")
                continue
            
            try:
                show_rates(base, target_currencies, file_path)
            except Exception as e:
                print(f"Ошибка: {e}")
        
        elif choice == '2':
            from_curr = input("\nВведите исходную валюту (например, USD): ").strip().upper()
            
            if not from_curr:
                print("Ошибка: код валюты не может быть пустым!")
                continue
            
            # Валидация исходной валюты
            is_valid, error_msg = validate_currency(from_curr, available_currencies)
            if not is_valid:
                print(f"Ошибка: {error_msg}")
                continue
            
            to_curr = input("Введите целевую валюту (например, RUB): ").strip().upper()
            
            if not to_curr:
                print("Ошибка: код валюты не может быть пустым!")
                continue
            
            # Валидация целевой валюты
            is_valid, error_msg = validate_currency(to_curr, available_currencies)
            if not is_valid:
                print(f"Ошибка: {error_msg}")
                continue
            
            try:
                amount_input = input("Введите сумму для конвертации: ").strip().replace(',', '.')
                amount = float(amount_input)
                
                if amount < 0:
                    print("Ошибка: сумма не может быть отрицательной!")
                    continue
                
                result = convert_currency_amount(from_curr, to_curr, amount, file_path)
                
                print(f"\n{'=' * 70}")
                print(f"  {amount:,.4f} {from_curr} = {result:,.4f} {to_curr}")
                print(f"{'=' * 70}\n")
            
            except ValueError:
                print("Ошибка: неверный формат числа!")
            except Exception as e:
                print(f"Ошибка: {e}")
        
        elif choice == '3':
            try:
                currencies = get_available_currencies(file_path)
                if currencies:
                    print(f"\nДоступные валюты ({len(currencies)}):")
                    print(", ".join(currencies))
                else:
                    print("Не удалось загрузить список валют.")
            except Exception as e:
                print(f"Ошибка: {e}")
        
        elif choice == '0':
            print("\nДо свидания!")
            break
        
        else:
            print("Неверный выбор! Пожалуйста, выберите 0, 1, 2 или 3.")


if __name__ == "__main__":
    main()

