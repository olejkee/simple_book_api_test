from pages.base_page import BasePage
import allure
import jsonschema
import json
from loguru import logger  # Импорт loguru

class OrdersPage(BasePage):
    """
    Класс для работы с заказами через API.
    
    Содержит методы для создания заказов, получения списка всех заказов
    и получения информации о конкретном заказе.
    """
    
    @allure.step("Создание заказа")
    def submit_order(self, token: str, book_id: int, customer_name: str):
        """
        Создает новый заказ на книгу.
        
        Args:
            token (str): Авторизационный токен пользователя
            book_id (int): Идентификатор книги для заказа
            customer_name (str): Имя клиента
            
        Returns:
            str: Идентификатор созданного заказа (orderId)
            
        Raises:
            AssertionError: Если статус код ответа не равен 201
            
        Example:
            order_id = orders_page.submit_order(token, 1, "Иван Иванов")
        """
        endpoint = "/orders"
        headers = {"Authorization": f"Bearer {token}"}  # Ключевой заголовок
        payload = {"bookId": book_id, "customerName": customer_name}
        logger.info(f"Создание заказа с bookId={book_id}, customerName={customer_name}  с токеном {token}")  # Лог действия
        response = self._send_request("POST", endpoint, headers=headers, json=payload)
        assert response.status_code == 201, f"Ожидали 201, получили {response.status_code}"
        order_id = response.json().get('orderId')
  
        # Загружаем схему из файла (создадим на следующем шаге)
        with open("schemas/order_create_schema.json", "r") as f:
            schema = json.load(f)
        
        # Валидация схемы
        jsonschema.validate(instance=response.json(), schema=schema)
        logger.debug(f"Заказ создан с ID {response.json().get('orderId')}")  # Лог детали

        return order_id

    @allure.step("Получение всех заказов")
    def get_all_orders(self, token: str, params=None):
        """
        Получает список всех заказов пользователя.
        
        Args:
            token (str): Авторизационный токен пользователя
            params (dict, optional): Параметры запроса (например, фильтры)
            
        Returns:
            list: Список заказов пользователя
            
        Raises:
            AssertionError: Если статус код ответа не равен 200
            
        Example:
            orders = orders_page.get_all_orders(token)
            orders = orders_page.get_all_orders(token, {"limit": 5})
        """
        endpoint = "/orders"
        headers = {"Authorization": f"Bearer {token}"}
        logger.info(f"Получение всех заказов с params: {params}")  # Лог действия
        response = self._send_request("GET", endpoint, headers=headers, params=params)
        assert response.status_code == 200, f"Ожидали 200, получили {response.status_code}"
        
        # Аналогично загрузке и валидации схемы для списка заказов
        with open("schemas/order_list_schema.json", "r") as f:
            schema = json.load(f)
        jsonschema.validate(instance=response.json(), schema=schema)
        
        orders = response.json()
        logger.debug(f"Получено {len(orders)} заказов")  # Лог результата
        return orders
    
    @allure.step("Получение одного заказа")
    def get_single_order(self, token: str,  order_id: str):
        """
        Получает информацию о конкретном заказе по его идентификатору.
        
        Args:
            token (str): Авторизационный токен пользователя
            order_id (str): Идентификатор заказа
            
        Returns:
            dict or None: Информация о заказе в виде словаря, 
                         либо None если заказ не найден или произошла ошибка
            
        Example:
            order = orders_page.get_single_order(token, "12345")
            if order:
                print(f"Книга в заказе: {order['bookId']}")
        """
        endpoint = f"/orders/{order_id}"
        headers = {"Authorization": f"Bearer {token}"}
        logger.info(f"Получение заказа с ID {order_id}")  # Лог действия
        response = self._send_request("GET", endpoint, headers=headers)
        if response.status_code != 200:
            logger.warning(f"Заказ с ID {order_id} не найден или ошибка")  # Лог предупреждения
            return None
        
        order = response.json()
        with open("schemas/order_schema.json", "r") as f:
            schema = json.load(f)
        jsonschema.validate(instance=order, schema=schema)

        logger.debug(f"Заказ получен: {order}")  # Лог детали
        return order
    
    @allure.step("Обновление заказа")
    def update_order(self, token: str, order_id: str, new_customer_name: str):
        """
        Обновляет информацию о заказе.
        
        Args:
            token (str): Авторизационный токен пользователя
            order_id (str): Идентификатор заказа
            new_customer_name (str): Новое имя клиента
            
        Returns:
            dict: Информация об обновленном заказе
            
        Raises:
            AssertionError: Если статус код ответа не равен 204
            AssertionError: Если заказ не был обновлен
            
        Example:
            order = orders_page.update_order(token, "12345", "Новое имя")
        """ 
        endpoint = f"/orders/{order_id}"
        headers = {"Authorization": f"Bearer {token}"}
        payload = {"customerName": new_customer_name}
        logger.info(f"Обновление заказа с ID {order_id}, новое имя клиента: {new_customer_name}")  # Лог действия
        response = self._send_request("PATCH", endpoint, headers=headers, json=payload)
        assert response.status_code == 204, f"Ожидали 204, получили {response.status_code}"
        
        logger.debug(f"Заказ обновлен:") 

    @allure.step("Удаление заказа")
    def delete_order(self, token: str, order_id: str):
        """
        Удаляет заказ по его идентификатору.
        
        Args:
            token (str): Авторизационный токен пользователя
            order_id (str): Идентификатор заказа для удаления
            
        Returns:
            bool: Успех удаления (True) или ошибка (False)
            
        Raises:
            ValueError: Если статус код ответа не ожидаемый (не 204 и не 404)
        """
        endpoint = f"/orders/{order_id}"
        headers = {"Authorization": f"Bearer {token}"}
        logger.info(f"Удаление заказа с ID {order_id}")  # Лог действия
        response = self._send_request("DELETE", endpoint, headers=headers, allow_errors=True)
        if response.status_code == 204:
            logger.debug(f"Заказ с ID {order_id} успешно удалён")
            return True  # Успех удаления
        elif response.status_code == 404:
            logger.warning(f"Заказ {order_id} не найден (404) — возможно, уже удалён")
            return False  # Или обработай как нужно
        else:
            logger.error(f"Неожиданный статус при удалении: {response.status_code} - {response.text}")
            allure.attach(str(response.text), name="Response Error", attachment_type=allure.attachment_type.TEXT)
            raise ValueError(f"Ошибка удаления: {response.status_code} - {response.text}")