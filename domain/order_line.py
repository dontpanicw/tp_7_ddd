"""
OrderLine - часть агрегата Order
"""
from dataclasses import dataclass
from decimal import Decimal
from domain.money import Money


@dataclass(frozen=True)
class OrderLine:
    """Строка заказа"""
    product_id: str
    product_name: str
    price: Money
    quantity: int

    def __post_init__(self):
        if self.quantity <= 0:
            raise ValueError("Количество должно быть больше нуля")
        if not self.product_id:
            raise ValueError("ID продукта не может быть пустым")
        if not self.product_name:
            raise ValueError("Название продукта не может быть пустым")

    def get_total(self) -> Money:
        """Вычисляет общую стоимость строки"""
        return self.price * self.quantity

