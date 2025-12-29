"""
Интерфейс платежного шлюза
"""
from abc import ABC, abstractmethod
from domain.money import Money


class PaymentGateway(ABC):
    """Интерфейс для работы с платежным шлюзом"""

    @abstractmethod
    def charge(self, order_id: str, money: Money) -> bool:
        """
        Выполняет списание средств
        
        Args:
            order_id: ID заказа
            money: Сумма для списания
            
        Returns:
            True если платеж успешен, False в противном случае
        """
        pass

