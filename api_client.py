import requests
import json


def get_currency_rates(base: str) -> dict:
    """
    Получает курсы валют относительно базовой валюты через API.
    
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
    
    except requests.exceptions.ConnectionError:
        raise Exception("Ошибка сети: не удалось подключиться к серверу. Проверьте интернет-соединение.")
    except requests.exceptions.Timeout:
        raise Exception("Ошибка сети: превышено время ожидания ответа от сервера.")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Ошибка сети при запросе к API: {str(e)}")
    except json.JSONDecodeError:
        raise Exception("Ошибка: сервер вернул некорректный ответ. Попробуйте позже.")

