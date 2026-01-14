import requests
from dotenv import load_dotenv
import os
import allure
from loguru import logger  # Импорт loguru

load_dotenv()

# Настройка loguru (по умолчанию в консоль, можно добавить файл: logger.add("logs/api.log"))
logger.info("Loguru инициализирован для API тестов")

class BasePage:
    """
    Базовый класс для работы с API.
    
    Содержит общие методы и настройки для всех страниц API.
    От этого класса наследуются все другие страницы (AuthPage, BooksPage, OrdersPage и т.д.).
    """
    
    def __init__(self):
        """
        Инициализирует базовую страницу.
        
        Загружает BASE_URL из переменных окружения .env файла.

        
        Raises:
            ValueError: Если BASE_URL не найден в .env файле
        """
        self.base_url = os.getenv('BASE_URL')
        if not self.base_url:
            raise ValueError("BASE_URL not found in .env")
        logger.debug(f"BasePage инициализирован с URL: {self.base_url}")  # Лог при создании

    @allure.step("Отправка HTTP-запроса")
    def _send_request(self, method: str, endpoint: str, headers=None, json=None, params=None, allow_errors=False):
        """
        Отправляет HTTP-запрос к API.
        
        Args:
            method (str): HTTP метод запроса ("GET", "POST", "PUT", "DELETE" и т.д.)
            endpoint (str): Эндпоинт API (например, "/books", "/orders/1")
            headers (dict, optional): Заголовки HTTP запроса
            json (dict, optional): Тело запроса в формате JSON
            params (dict, optional): Параметры запроса (query parameters)
            allow_errors (bool, optional): Если True, не вызывает исключение при HTTP ошибках.
                                         По умолчанию False.
            
        Returns:
            requests.Response: Объект ответа requests
            
        Example:
            base_page = BasePage()
            response = base_page._send_request("GET", "/books", params={"type": "fiction"})
        """
        url = f"{self.base_url}{endpoint}"
        logger.info(f"Отправка {method} запроса на {url} с params={params}, json={json}")  # Лог запроса
        
        response = requests.request(method, url, headers=headers, json=json, params=params)
        
        logger.debug(f"Получен ответ: статус {response.status_code}, тело {response.text[:100]}...")  # Лог ответа (усекаем для краткости)
        
        if not response.ok and not allow_errors:
            logger.error(f"Ошибка в запросе: {response.status_code} - {response.text}")
            allure.attach(str(response.text), name="Response Error", attachment_type=allure.attachment_type.TEXT)
            response.raise_for_status()
        return response
    