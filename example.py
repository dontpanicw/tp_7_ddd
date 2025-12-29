"""
Пример использования системы оплаты заказа
"""
from decimal import Decimal
from domain.order import Order
from domain.order_line import OrderLine
from domain.money import Money
from application.pay_order_use_case import PayOrderUseCase
from infrastructure.in_memory_order_repository import InMemoryOrderRepository
from infrastructure.fake_payment_gateway import FakePaymentGateway


def main():
    """Демонстрация работы системы оплаты заказа"""
    
    # Создаем зависимости
    order_repository = InMemoryOrderRepository()
    payment_gateway = FakePaymentGateway(should_succeed=True)
    use_case = PayOrderUseCase(order_repository, payment_gateway)
    
    # Создаем заказ
    print("=== Создание заказа ===")
    order = Order("order-001")
    
    # Добавляем товары
    line1 = OrderLine(
        product_id="prod-1",
        product_name="Ноутбук",
        price=Money(Decimal("50000.00")),
        quantity=1
    )
    line2 = OrderLine(
        product_id="prod-2",
        product_name="Мышь",
        price=Money(Decimal("1500.00")),
        quantity=2
    )
    
    order.add_line(line1)
    order.add_line(line2)
    
    print(f"Заказ создан: {order.id}")
    print(f"Количество товаров: {len(order.lines)}")
    print(f"Итоговая сумма: {order.get_total()}")
    print(f"Статус: {order.status.value}")
    
    # Сохраняем заказ
    order_repository.save(order)
    
    # Оплачиваем заказ
    print("\n=== Оплата заказа ===")
    result = use_case.execute("order-001")
    
    print(f"Успех: {result.success}")
    print(f"Сообщение: {result.message}")
    
    # Проверяем статус после оплаты
    paid_order = order_repository.get_by_id("order-001")
    print(f"Статус после оплаты: {paid_order.status.value}")
    
    # Проверяем историю платежей
    charges = payment_gateway.get_charges()
    print(f"\nКоличество платежей: {len(charges)}")
    if charges:
        print(f"Последний платеж: {charges[0][1]} для заказа {charges[0][0]}")


if __name__ == "__main__":
    main()

