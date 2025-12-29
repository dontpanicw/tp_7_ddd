"""
Use-case для оплаты заказа
"""
from dataclasses import dataclass
from domain.interfaces.order_repository import OrderRepository
from domain.interfaces.payment_gateway import PaymentGateway
from domain.order import Order


@dataclass
class PayOrderResult:
    """Результат оплаты заказа"""
    success: bool
    message: str
    order_id: str


class PayOrderUseCase:
    """Use-case для оплаты заказа"""

    def __init__(
        self,
        order_repository: OrderRepository,
        payment_gateway: PaymentGateway
    ):
        self._order_repository = order_repository
        self._payment_gateway = payment_gateway

    def execute(self, order_id: str) -> PayOrderResult:
        """
        Выполняет оплату заказа
        
        Args:
            order_id: ID заказа для оплаты
            
        Returns:
            PayOrderResult с результатом операции
        """
        # Загружаем заказ через OrderRepository
        order = self._order_repository.get_by_id(order_id)
        
        if order is None:
            return PayOrderResult(
                success=False,
                message=f"Заказ с ID {order_id} не найден",
                order_id=order_id
            )

        try:
            # Проверяем валидность заказа перед оплатой
            if order.is_empty():
                raise ValueError("Нельзя оплатить пустой заказ")
            
            if order.status.value == "paid":
                raise ValueError("Заказ уже оплачен")
            
            total = order.get_total()
            if total.amount == 0:
                raise ValueError("Нельзя оплатить заказ с нулевой суммой")
            
            # Вызываем платёж через PaymentGateway
            payment_success = self._payment_gateway.charge(order_id, total)
            
            if not payment_success:
                # Если платеж не прошел, возвращаем ошибку
                # Статус заказа не меняется
                return PayOrderResult(
                    success=False,
                    message="Платеж не прошел",
                    order_id=order_id
                )
            
            # Выполняем доменную операцию оплаты (меняем статус)
            order.pay()
            
            # Сохраняем заказ
            self._order_repository.save(order)
            
            return PayOrderResult(
                success=True,
                message="Заказ успешно оплачен",
                order_id=order_id
            )
            
        except ValueError as e:
            return PayOrderResult(
                success=False,
                message=str(e),
                order_id=order_id
            )

