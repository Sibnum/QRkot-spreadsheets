import httpx

from typing import Optional
from fastapi import HTTPException, status


class YandexDiskClient:
    """Клиент для API Яндекс Диска."""

    def __init__(self, token: str):
        self.token = token
        self.base_url = 'https://cloud-api.yandex.net/v1/disk'
        self.headers = {'Authorization': f'OAuth {token}'}
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._client:
            await self._client.aclose()

    async def create_excel_file(
            self,
            title: str,
            folder: str = 'QRKot Reports'
    ) -> tuple[str, str]:
        """Создаёт .xlsx и возвращает ссылку для загрузки и путь к файлу."""
        