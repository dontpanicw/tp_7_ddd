"""
Fake реализация платежного шлюза для тестирования
"""
from domain.interfaces.payment_gateway import PaymentGateway
from domain.money import Money


class FakePaymentGateway(PaymentGateway):
    """Fake реализация платежного шлюза"""

    def __init__(self, should_succeed: bool = True):
        """
        Args:
            should_succeed: Если True, платежи всегда успешны, иначе всегда неудачны
        """
        self._should_succeed = should_succeed
        self._charges: list[tuple[str, Money]] = []

    def charge(self, order_id: str, money: Money) -> bool:
        """Выполняет списание средств"""
        self._charges.append((order_id, money))
        return self._should_succeed

    def get_charges(self) -> list[tuple[str, Money]]:
        """Возвращает список всех выполненных списаний"""
        return self._charges.copy()

    def reset(self) -> None:
        """Сбрасывает историю списаний"""
        self._charges.clear()

