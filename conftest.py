import pytest
from faker import Faker
from pages.auth_page import AuthPage
from dataclasses import dataclass
from pages.books_page import BooksPage
from pages.orders_page import OrdersPage

@dataclass  # Декоратор создает класс данных
class ClientData:
    """
    Класс данных для хранения информации о клиенте.
    
    Attributes:
        name (str): Имя клиента
        email (str): Электронная почта клиента
    """
    name: str
    email: str

fake = Faker()  # Инициализируем Faker

@pytest.fixture(scope="session")
def auth_token():
    """
    Fixture, который регистрирует клиента и возвращает токен аутентификации.
    
    Регистрирует нового клиента с уникальными именем и email, используя Faker,
    и возвращает токен доступа для аутентификации в других тестах.
    
    Yields:
        str: Токен доступа для аутентификации
        
    Example:
        def test_something(auth_token):
            # auth_token будет содержать действительный токен доступа
            pass
    """
    
    auth_page = AuthPage()
    # Генерируем фейковые данные с Faker
    client = ClientData(
        name=fake.name(),  # Уникальное имя
        email=fake.email()  # Уникальный email
    )
    token = auth_page.register_client(client.name, client.email)
    yield token  # Yields для использования в тестах (teardown не нужен, так как токен временный)

@pytest.fixture(scope="session")
def books_page():
    """
    Fixture, который возвращает страницу книг.
    
    Создает и возвращает экземпляр класса BooksPage для работы с API книг.
    
    Returns:
        BooksPage: Экземпляр класса BooksPage
        
    Example:
        def test_books(books_page):
            # books_page будет содержать экземпляр BooksPage
            books = books_page.get_books()
    """
    return BooksPage()  # Просто создаём и yields не нужен, так как нет teardown

@pytest.fixture(scope="session")
def orders_page():
    """
    Fixture, который возвращает страницу заказов.
    
    Создает и возвращает экземпляр класса OrdersPage для работы с API заказов.
    
    Returns:
        OrdersPage: Экземпляр класса OrdersPage
        
    Example:
        def test_orders(orders_page):
            # orders_page будет содержать экземпляр OrdersPage
            order_id = orders_page.submit_order(token, 1, "Имя клиента")
    """
    return OrdersPage()

@pytest.fixture
def test_order(orders_page, auth_token):
    """
    Fixture, который создает заказ с book_id=1 и возвращает его идентификатор и имя клиента.
    
    Создает тестовый заказ, который может быть использован в тестах, 
    и автоматически удаляет его после завершения теста.
    
    Args:
        orders_page (OrdersPage): Page для работы с заказами
        auth_token (str): Авторизационный токен пользователя
    
    Yields:
        tuple: Кортеж из идентификатора заказа и имени клиента
        
    Teardown:
        Автоматически удаляет созданный заказ после завершения теста
        
    Example:
        def test_single_order(orders_page, auth_token, test_order):
            order_id, customer_name = test_order
            # Работа с тестовым заказом
    """
    original_customer_name = fake.name()  # Генерация имени
    order_id = orders_page.submit_order(auth_token, book_id=1, customer_name=original_customer_name)  # Создание с book_id=1
    yield order_id, original_customer_name  # Передача order_id тесту
    orders_page.delete_order(auth_token, order_id)  # teardown: удаление заказа после теста