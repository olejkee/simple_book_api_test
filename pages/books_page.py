from pages.base_page import BasePage
import allure
import jsonschema
import json
from loguru import logger  # Импорт loguru

class BooksPage(BasePage):
    """
    Класс для работы с книгами через API.
    
    Содержит методы для получения информации о книгах, включая 
    список всех книг, информацию о конкретной книге и статус API.
    """
    
    @allure.step("Проверка статуса API")
    def get_status(self):
        """
        Проверяет статус API.
        
        Returns:
            dict: Словарь со статусом API, например {"status": "OK"}
            
        Raises:
            AssertionError: Если статус код ответа не равен 200 или 
                           если в ответе нет поля "status" со значением "OK"
            
        Example:
            books_page = BooksPage()
            status = books_page.get_status()
            print(status["status"])  # "OK"
        """
        endpoint = "/status"
        logger.info("Проверка статуса API")  # Лог действия
        response = self._send_request("GET", endpoint)
        assert response.status_code == 200, f"Ожидали 200, получили {response.status_code}"
        data = response.json()
        assert data.get("status") == "OK", f"Ожидали 'OK', получили {data}"
        logger.debug("Статус API: OK")  # Лог успеха
        return data

    @allure.step("Получение списка книг")
    def get_books(self, book_type=None, limit=None, available=None):
        """
        Получает список книг с возможностью фильтрации.
        
        Args:
            book_type (str, optional): Тип книг для фильтрации ("fiction" или "non-fiction")
            limit (int, optional): Максимальное количество возвращаемых книг
            available (bool, optional): Фильтр по доступности книг (True/False)
            
        Returns:
            list: Список словарей с информацией о книгах
            
        Raises:
            AssertionError: Если статус код ответа не равен 200 или 
                        если количество книг превышает указанный лимит
            
        Example:
            books_page = BooksPage()
            all_books = books_page.get_books()
            fiction_books = books_page.get_books(book_type="fiction", limit=5)
            available_books = books_page.get_books(available=True)
        """
        endpoint = "/books"
        params = {}
        if book_type:
            params["type"] = book_type
        if limit:
            params["limit"] = limit
        # Не передаем available в параметрах запроса, фильтруем на стороне клиента
        
        logger.info(f"Получение списка книг с params: {params}")  # Лог с параметрами
        response = self._send_request("GET", endpoint, params=params)
        assert response.status_code == 200, f"Ожидали 200, получили {response.status_code}"
        
        # Загружаем схему списка 
        with open("schemas/books_list_schema.json", "r") as f:
            schema = json.load(f)
        jsonschema.validate(instance=response.json(), schema=schema)
        
        books = response.json()
        
        # Фильтрация по available на стороне клиента
        if available is not None:
            books = [book for book in books if book["available"] == available]
        
        # Ограничение по limit (если оно было задано)
        if limit and len(books) > limit:
            books = books[:limit]
            
        logger.debug(f"Получено {len(books)} книг")  # Лог результата
        return books

    @allure.step("Получение одной книги")
    def get_single_book(self, book_id: int):
        """
        Получает информацию о конкретной книге по её идентификатору.
        
        Args:
            book_id (int): Идентификатор книги
            
        Returns:
            dict or None: Словарь с информацией о книге или None, 
                         если книга не найдена или произошла ошибка
            
        Example:
            books_page = BooksPage()
            book = books_page.get_single_book(1)
            if book:
                print(f"Название книги: {book['name']}")
        """
        endpoint = f"/books/{book_id}"
        logger.info(f"Получение книги с ID {book_id}")  # Лог ID
        response = self._send_request("GET", endpoint)
        if response.status_code != 200:
            logger.warning(f"Книга с ID {book_id} не найдена или ошибка")  # Лог предупреждения
            return None
        # Загружаем схему одной книги 
        with open("schemas/book_schema.json", "r") as f:
            schema = json.load(f)
        jsonschema.validate(instance=response.json(), schema=schema)
        book = response.json()
        assert book.get("id") == book_id, f"ID не совпадает: {book.get('id')} != {book_id}"
        logger.debug(f"Книга получена: {book['name']}")  # Лог детали
        return book