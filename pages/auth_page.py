from pages.base_page import BasePage
import allure
import jsonschema
import json

class AuthPage(BasePage):
    """
    Класс для работы с аутентификацией через API.
    
    Содержит методы для регистрации клиентов и получения токенов доступа.
    """
    
    @allure.step("Регистрация клиента API")
    def register_client(self, client_name: str, client_email: str):
        """
        Регистрирует нового клиента API и возвращает токен доступа.
        
        Args:
            client_name (str): Имя клиента
            client_email (str): Электронная почта клиента
            
        Returns:
            str: Токен доступа для аутентификации клиента
            
        Raises:
            AssertionError: Если статус код ответа не равен 201
            
        Example:
            auth_page = AuthPage()
            token = auth_page.register_client("John Doe", "john@example.com")
        """
        endpoint = "/api-clients/"
        payload = {
            "clientName": client_name,
            "clientEmail": client_email
        }
        response = self._send_request("POST", endpoint, json=payload)
        
        # Валидация статуса
        assert response.status_code == 201, f"Ожидали 201, получили {response.status_code}"
        
        # Загружаем схему из файла (создадим на следующем шаге)
        with open("schemas/auth_schema.json", "r") as f:
            schema = json.load(f)
        
        # Валидация схемы
        jsonschema.validate(instance=response.json(), schema=schema)
        
        response_data = response.json()
        assert "accessToken" in response_data, "Access token is not present in response"
        return response_data["accessToken"]