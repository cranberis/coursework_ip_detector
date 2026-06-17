from __future__ import annotations
from dotenv import load_dotenv
import os
import requests
import json
from datetime import datetime


load_dotenv()
TOKEN = os.getenv('YANDEX_DISK_POLIGON_TOKEN')


class IpifyClient:
    """Клиент для работы с API сервиса ipify.org для получения IP-адреса."""
    BASE_URL = 'https://api.ipify.org'

    def __init__(self) -> None:
        self._user_ip: str | None = None
    
    @property
    def current_ip(self) -> str | None:
        """Возвращает текущий IP-адрес пользователя."""
        return self._user_ip

    def fetch_ip(self) -> None:
        """Получает текущий IP-адрес пользователя и сохраняет его во внутреннее состояние."""
        try:
            params = {
                "format": "json"
            }
            response = requests.get(self.BASE_URL, params=params)
            response.raise_for_status()
            self._user_ip = response.json()["ip"]
            return None
        except requests.RequestException as e:
            print(f"Ошибка: {e}")
            return None


class IpinfoClient:
    """Клиент для получения географической информации по IP через ipinfo.io."""
    BASE_URL = 'https://ipinfo.io'

    def __init__(self) -> None:
        self._user: IpifyClient = IpifyClient()
        self._json_data: dict | None = None
        self.response_url: str | None = None
    
    def get_ip_info(self) -> dict | None:
        """Получает геоданные по текущему IP.

        Возвращает словарь с информацией или None при ошибке.

        """
        self._user.fetch_ip()
        user_id = self._user.current_ip
        if user_id:
            try:
                response = requests.get(f'{self.BASE_URL}/{user_id}/geo')
                response.raise_for_status()
                self._json_data = response.json()
                self.response_url = response.url
                return self._json_data
            except requests.RequestException as e:
                print(f"Ошибка: {e}")
                return None
        else:
            print("Не удалось получить данные")
            return None
    
    def __str__(self) -> str:
        """Возвращает JSON-представление геоданных для вывода в консоль."""
        if self._json_data:
            return json.dumps(self._json_data, ensure_ascii=False, indent=2)
        else:
            return "Для отображения данных необходимо вызвать self.get_ip_info"


class YandexDiskClient:
    """Клиент для загрузки данных на Яндекс.Диск через REST API."""
    BASE_URL = 'https://cloud-api.yandex.net/v1/disk'
    headers = {
        "Authorization": f"OAuth {TOKEN}"
    }

    def __init__(self, user_info: IpinfoClient) -> None:
        self.dir_path: str | None = None
        self.user_info: str = f"{user_info}"
        self.download_url: str | None = user_info.response_url
        self._response_code: int | None = None
    
    def dir_create(self, dir_path: str) -> None:
        """Создаёт папку на Яндекс.Диске.  Если папка уже существует, не вызывает ошибку."""
        self.dir_path = dir_path
        try:
            params = {
                "path": self.dir_path
            }
            response = requests.put(f'{self.BASE_URL}/resources', params=params, headers=self.headers)
            self._response_code = response.status_code
            response.raise_for_status()
            print(f"Каталог для сохранения данных {self.dir_path} создан")
            return None
        except requests.RequestException as e:
            if self._response_code == 409:
                print(f"Каталог {self.dir_path} уже существует")
                return None
            else:
                print(f"Ошибка: {e}")
                return None
    
    def save_data(self) -> None:
        """Загружает JSON-данные на Яндекс.Диск в указанную папку."""
        if self.dir_path:
            try:
                file_name = datetime.now().strftime('ipinfo_%Y-%m-%d_%H-%M-%S.json')
                params = {
                    "path": f"{self.dir_path}/{file_name}",
                    "url": self.download_url
                }
                response = requests.post(f'{self.BASE_URL}/resources/upload', params=params, headers=self.headers)
                response.raise_for_status()
                print(f"Полученные данные:\n{self.user_info}\nуспешно сохранены на диск в {params['path']}")
                return None
            except requests.RequestException as e:
                print(f"Ошибка: {e}")
                return None
        else:
            print("Для сохранения данных необходимо указать путь до файла")
            return None
                

def main() -> None:
    """Основная функция программы.  Создаёт экземпляры классов и запускает процесс."""
    user_info = IpinfoClient()
    print(user_info)
    user_info.get_ip_info()
    print(user_info)
    data_saver = YandexDiskClient(user_info=user_info)
    data_saver.dir_create('/pyapi_154')
    data_saver.save_data()


if __name__ == "__main__":
    main()
