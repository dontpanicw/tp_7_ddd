"""
Интерфейс репозитория заказов
"""
from abc import ABC, abstractmethod
from typing import Optional
from domain.order import Order


class OrderRepository(ABC):
    """Интерфейс для работы с заказами"""

    @abstractmethod
    def get_by_id(self, order_id: str) -> Optional[Order]:
        """Получает заказ по ID"""
        pass

    @abstractmethod
    def save(self, order: Order) -> None:
        """Сохраняет заказ"""
        pass

