import pytest
import allure
from loguru import logger  
from faker import Faker

fake = Faker()

@allure.title("Создание заказа на книгу")
@pytest.mark.parametrize("book_id", [1, 3, 4])
def test_submit_order(orders_page, auth_token, book_id):
    """
    Тест создания заказа на книгу.
    
    Args:
        orders_page (OrdersPage): Объект страницы заказов
        auth_token (str): Авторизационный токен пользователя
        book_id (int): Идентификатор книги для заказа
    
    Asserts:
        - Идентификатор заказа не пустой
    """
    customer_name = fake.name()
    order_id = orders_page.submit_order(token=auth_token, book_id=book_id, customer_name=customer_name)
    assert order_id, "Order ID должен быть не пустым"
    logger.info(f"Тест создания заказа пройден для клиента {customer_name} с book_id={book_id} с order_id={order_id}")    

@allure.title("Получение всех заказов")
def test_get_all_orders(orders_page, auth_token):
    """
    Тест получения всех заказов.
    
    Создаёт 3 заказа с разными book_id, получает список заказов (с token!) 
    и проверяет, что все заказы есть в списке.
    
    Args:
        orders_page (OrdersPage): Объект страницы заказов
        auth_token (str): Авторизационный токен пользователя
        
    Asserts:
        - Возвращается список заказов
        - Список содержит не менее 3 заказов
        - Все созданные заказы присутствуют в списке
    """
    # Генерируем уникальные имена для каждого заказа
    customer_name1 = fake.name()
    customer_name2 = fake.name()
    customer_name3 = fake.name()

    # Создаём 3 заказа с разными book_id
    order_id1 = orders_page.submit_order(token=auth_token, book_id=1, customer_name=customer_name1)
    order_id2 = orders_page.submit_order(token=auth_token, book_id=3, customer_name=customer_name2)
    order_id3 = orders_page.submit_order(token=auth_token, book_id=4, customer_name=customer_name3)

    # Получаем список заказов (с token!)
    orders = orders_page.get_all_orders(auth_token)

    assert len(orders) >= 3, f"Ожидали 3 заказа, получили {len(orders)}"
    assert order_id1 in [order['id'] for order in orders], f"Order ID {order_id1} не найден в списке заказов"
    assert order_id2 in [order['id'] for order in orders], f"Order ID {order_id2} не найден в списке заказов"
    assert order_id3 in [order['id'] for order in orders], f"Order ID {order_id3} не найден в списке заказов"
    logger.info (f"Тест получения всех заказов пройден, получено {len(orders)} заказов")

@allure.title("Получение одного заказа")
def test_get_single_order(orders_page, auth_token, test_order):
    """
    Тест получения информации о конкретном заказе.
    
    Args:
        orders_page (OrdersPage): Объект страницы заказов
        auth_token (str): Авторизационный токен пользователя
        test_order (tuple): Кортеж с идентификатором заказа и именем клиента
        
    Asserts:
        - Заказ найден
        - Ответ является словарем
        - ID заказа совпадает с ожидаемым
        - bookId заказа равен 1 (так как в фикстуре создается заказ с book_id=1)
        - Имя клиента в заказе совпадает с ожидаемым
    """
    order_id, expected_customer_name = test_order  # Разбор tuple из фикстуры
    order = orders_page.get_single_order(auth_token, order_id)

    assert order is not None, "Заказ не найден"
    assert isinstance(order, dict), "Ответ должен быть словарем (JSON-объектом)"
    assert "id" in order and order["id"] == order_id, "ID заказа не совпадает с ожидаемым"
    assert "bookId" in order and order["bookId"] == 1, "bookId заказа не совпадает с ожидаемым"  # Если book_id=1 в фикстуре
    assert "customerName" in order and order["customerName"] == expected_customer_name, "customerName заказа не совпадает с ожидаемым"

    logger.info(f"Тест получения одного заказа пройден для order_id={order_id}")

@allure.title("Обновление заказа")
def test_update_order(orders_page, auth_token, test_order):
    """
    Тест обновления информации о заказе.
    
    Args:
        orders_page (OrdersPage): Объект страницы заказов
        auth_token (str): Авторизационный токен пользователя
        test_order (tuple): Кортеж с идентификатором заказа и именем клиента
        
    Asserts:
        - Обновленное имя клиента совпадает с новым значением
        - Обновленное имя клиента отличается от оригинального
    """
    order_id, original_customer_name = test_order
    new_customer_name = fake.name()
    
    # Обновляем заказ
    orders_page.update_order(auth_token, order_id, new_customer_name)

    # Получаем обновленный заказ
    updated_order = orders_page.get_single_order(auth_token, order_id)

    assert updated_order["customerName"] == new_customer_name, f"Имя не обновлено: ожидали {new_customer_name}, получили {updated_order['customerName']}"
    assert updated_order["customerName"] != original_customer_name, f"Имя не изменилось: осталось {original_customer_name}"

    logger.info(f"Тест обновления заказа пройден для order_id={order_id}, новое имя={new_customer_name}")

@allure.title("Успешное удаление заказа")
def test_delete_order_success(orders_page, auth_token, test_order):
    """
    Тест успешного удаления заказа.
    
    Args:
        orders_page (OrdersPage): Объект страницы заказов
        auth_token (str): Авторизационный токен пользователя
        test_order (tuple): Кортеж с идентификатором заказа и именем клиента
        
    Asserts:
        - Удаление проходит успешно (возвращается True)
        - После удаления заказ не доступен (возвращается 404 ошибка)
    """
    order_id, _ = test_order  # Разбор tuple из фикстуры (teardown отключим или учтём)

    with allure.step("Удаление заказа"):
        success = orders_page.delete_order(auth_token, order_id)
        assert success is True, "Ожидали успешное удаление (204)"

    with allure.step("Проверка, что заказ удалён (GET возвращает 404)"):
        response = orders_page._send_request("GET", f"/orders/{order_id}", 
                                             headers={"Authorization": f"Bearer {auth_token}"}, 
                                             allow_errors=True)
        assert response.status_code == 404, f"Ожидаем 404, но получили {response.status_code}"
        allure.attach(str(response.text), name="Response After Delete", attachment_type=allure.attachment_type.TEXT)

    logger.info(f"Тест успешного удаления заказа пройден для order_id={order_id}")

@allure.title("Удаление несуществующего заказа (идемпотентность)")
def test_delete_nonexistent_order(orders_page, auth_token):
    """
    Тест удаления несуществующего заказа (идемпотентность).
    
    Args:
        orders_page (OrdersPage): Объект страницы заказов
        auth_token (str): Авторизационный токен пользователя
        
    Asserts:
        - Удаление несуществующего заказа возвращает False
    """
    invalid_order_id = "invalid_id_123"  # Несуществующий ID

    with allure.step("Попытка удаления несуществующего заказа"):
        success = orders_page.delete_order(auth_token, invalid_order_id)
        assert success is False, "Ожидали, что заказ уже 'удалён' (404)"