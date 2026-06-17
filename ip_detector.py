from __future__ import annotations
import requests
import json


class IpifyClient:

    BASE_URL = 'https://api.ipify.org'

    def __init__(self) -> None:
        self._user_ip: str | None = None
    
    @property
    def current_ip(self) -> str | None:
        return self._user_ip

    def fetch_ip(self) -> None:
        try:
            params = {"format": "json"}
            response = requests.get(self.BASE_URL, params=params)
            response.raise_for_status()
            self._user_ip = response.json()["ip"]
            return None
        except requests.RequestException as e:
            print(f"Ошибка: {e}")
            return None


class IpinfoClient:

    BASE_URL = 'https://ipinfo.io'

    def __init__(self) -> None:
        self._user: IpifyClient = IpifyClient()
        self._json_data: dict | None = None
    
    def get_ip_info(self) -> dict | None:
        self._user.fetch_ip()
        user_id = self._user.current_ip
        if user_id:
            try:
                response = requests.get(f'{self.BASE_URL}/{user_id}/geo')
                response.raise_for_status()
                self._json_data = response.json()
                return self._json_data
            except requests.RequestException as e:
                print(f"Ошибка: {e}")
                return None
        else:
            print("Не удалось получить данные")
            return None
    
    def __str__(self) -> str:
        if self._json_data:
            return json.dumps(self._json_data, ensure_ascii=False, indent=2)
        else:
            return "Для отображения данных необходимо вызвать self.get_ip_info"


user_info = IpinfoClient()
print(user_info)
user_info.get_ip_info()
print(user_info)
