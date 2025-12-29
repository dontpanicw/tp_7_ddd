"""
In-memory реализация репозитория заказов
"""
from typing import Optional, Dict
from domain.order import Order
from domain.interfaces.order_repository import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """In-memory реализация репозитория заказов"""

    def __init__(self):
        self._orders: Dict[str, Order] = {}

    def get_by_id(self, order_id: str) -> Optional[Order]:
        """Получает заказ по ID"""
        return self._orders.get(order_id)

    def save(self, order: Order) -> None:
        """Сохраняет заказ"""
        # Создаем копию заказа для сохранения
        # В реальной системе здесь была бы сериализация
        self._orders[order.id] = order

