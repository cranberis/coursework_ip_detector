from __future__ import annotations
import requests


class IpifyClient:

    BASE_URL = 'https://api.ipify.org'

    def __init__(self) -> None:
        self._user_ip: str | None = None
        self.fetch_ip()
    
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
        self.info: str = ''
    
    def get_ip_info(self) -> dict | None:
        self._user.fetch_ip()
        user_id = self._user.current_ip
        try:
            response = requests.get(f'{self.BASE_URL}/{user_id}/geo')
            response.raise_for_status()
            self.info = response.text
            return response.json()
        except requests.RequestException as e:
            print(f"Ошибка: {e}")
            return None
    
    def __str__(self) -> str:
        return self.info


user_info = IpinfoClient()
user_info.get_ip_info()
print(user_info)
