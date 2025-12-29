"""
Order - сущность, агрегат заказа
"""
from decimal import Decimal
from typing import List
from domain.order_status import OrderStatus
from domain.order_line import OrderLine
from domain.money import Money


class Order:
    """Сущность заказа"""

    def __init__(self, order_id: str, lines: List[OrderLine] = None):
        self._id = order_id
        self._lines: List[OrderLine] = lines or []
        self._status = OrderStatus.CREATED

    @property
    def id(self) -> str:
        return self._id

    @property
    def status(self) -> OrderStatus:
        return self._status

    @property
    def lines(self) -> List[OrderLine]:
        return self._lines.copy()

    def add_line(self, line: OrderLine) -> None:
        """Добавляет строку в заказ"""
        if self._status == OrderStatus.PAID:
            raise ValueError("Нельзя изменять заказ после оплаты")
        self._lines.append(line)

    def remove_line(self, product_id: str) -> None:
        """Удаляет строку из заказа"""
        if self._status == OrderStatus.PAID:
            raise ValueError("Нельзя изменять заказ после оплаты")
        self._lines = [line for line in self._lines if line.product_id != product_id]

    def get_total(self) -> Money:
        """Вычисляет итоговую сумму заказа"""
        if not self._lines:
            return Money(Decimal("0"))
        
        total = Money(Decimal("0"))
        for line in self._lines:
            total = total + line.get_total()
        return total

    def pay(self) -> None:
        """Выполняет оплату заказа"""
        if not self._lines:
            raise ValueError("Нельзя оплатить пустой заказ")
        
        if self._status == OrderStatus.PAID:
            raise ValueError("Заказ уже оплачен")
        
        # Проверка инварианта: итоговая сумма равна сумме строк
        calculated_total = self.get_total()
        if calculated_total.amount == Decimal("0"):
            raise ValueError("Нельзя оплатить заказ с нулевой суммой")
        
        self._status = OrderStatus.PAID

    def rollback_payment(self) -> None:
        """Откатывает статус оплаты (для случаев неудачного платежа)"""
        if self._status == OrderStatus.PAID:
            self._status = OrderStatus.CREATED

    def is_empty(self) -> bool:
        """Проверяет, пуст ли заказ"""
        return len(self._lines) == 0

