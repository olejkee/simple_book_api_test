import pytest
import allure
from loguru import logger  # Для дополнительного логирования в тестах, если нужно

@allure.title("Проверка статуса API")
def test_api_status(books_page):
    """
    Тест проверяет, что статус API является "OK".
    """
    
    status = books_page.get_status()
    assert status["status"] == "OK"
    logger.info("Тест статуса пройден")  # Опциональный лог в тесте

@allure.title("Получение списка книг с параметрами")
@pytest.mark.parametrize("book_type, limit, available, expected_max_len", [
    ("fiction", 5, None, 5),
    ("non-fiction", 10, None, 10),
    (None, None, True, 20),
    (None, None, False, 20),
    ("fiction", None, True, 20)
])
def test_get_books_with_params(books_page, book_type, limit, available, expected_max_len):
    """
    Тест проверяет, что API возвращает список книг с указанными типом, лимитом и доступностью.
    Параметры:
        book_type - тип книги (None - все книги, fiction - художественная литература, non-fiction - документальная литература)
        limit - лимит количества возвращаемых книг
        available - доступность книги (None - все книги, True - доступные книги, False - недоступные книги)
        expected_max_len - ожидаемый максимальный размер списка
    """
    books = books_page.get_books(book_type=book_type, limit=limit, available=available)
    assert len(books) <= expected_max_len
    if book_type:
        for book in books:
            assert book["type"] == book_type, f"Тип не совпадает: {book['type']}"
    if available is not None:
        for book in books:
            assert book["available"] == available, f"Доступность не совпадает: {book['available']}"
    logger.debug(f"Тест списка книг пройден для {book_type}/{limit}/{available}")

@allure.title("Получение одной книги")
@pytest.mark.parametrize("book_id", [1, 2, 3])  # ID из доки (1-6 обычно)
def test_get_single_book(books_page, book_id):
    """
    Тест проверяет, что API возвращает книгу с указанным ID.
    Параметры:
        book_id - ID книги (1-6 обычно)
    """
    book = books_page.get_single_book(book_id)
    assert book is not None
    assert book["id"] == book_id

@allure.title("Неверный book_id")
@pytest.mark.parametrize("invalid_id", [0, 999, "abc"])  # Invalid случаи
def test_invalid_book_id(books_page, invalid_id):
    """
    Тест проверяет, что API возвращает ошибку 400 или 404 при указании неверного ID книги.
    Параметры:
        invalid_id - неверный ID книги (0, 999, "abc")
    """
    with pytest.raises(Exception) as exc_info:  # Ожидаем ошибку
        books_page.get_single_book(invalid_id)
    assert "400" in str(exc_info.value) or "404" in str(exc_info.value), "Ожидали 400/404"
    logger.warning(f"Тест на invalid ID {invalid_id} пройден с ошибкой")