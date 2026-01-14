import pytest
import allure
from pages.auth_page import AuthPage
from dataclasses import dataclass
from faker import Faker

fake = Faker()

@dataclass
class ClientData:
    name: str
    email: str

@allure.title("Успешная регистрация клиента")
@pytest.mark.parametrize("client_data", [
    ClientData(name=fake.name(), email=fake.email()),  # Набор 1
    ClientData(name=fake.name(), email=fake.email()),  # Набор 2
    ClientData(name=fake.name(), email=fake.email())   # Набор 3
])
def test_successful_registration(client_data: ClientData):
    """
    Тест успешной регистрации клиента.
    
    Проверяет, что клиент может успешно зарегистрироваться и получить токен доступа.
    
    Args:
        client_data (ClientData): Данные клиента (имя и email)
        
    Asserts:
        - Токен доступа не пустой
    """
    auth_page = AuthPage()
    token = auth_page.register_client(client_data.name, client_data.email)
    assert token, "Токен должен быть не пустым"  # Простая проверка

@allure.title("Ошибка при дублирующей регистрации")
def test_duplicate_registration_error():
    """
    Тест ошибки при попытке повторной регистрации.
    
    Проверяет, что при попытке зарегистрировать клиента с теми же данными 
    дважды возникает ошибка 409 Conflict.
    
    Asserts:
        - Возникает исключение при повторной регистрации
        - Код ошибки 409
    """
    auth_page = AuthPage()
    client = ClientData(name=fake.name(), email=fake.email())
    
    # Первая регистрация (успех)
    auth_page.register_client(client.name, client.email)
    
    # Вторая — должна вызвать ошибку
    with pytest.raises(Exception) as exc_info:  # Ожидаем исключение
        auth_page.register_client(client.name, client.email)
    assert "409" in str(exc_info.value), "Ожидали 409 конфликт"