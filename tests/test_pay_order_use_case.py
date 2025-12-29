"""
Тесты для use-case оплаты заказа
"""
import unittest
from decimal import Decimal
from domain.order import Order
from domain.order_line import OrderLine
from domain.money import Money
from domain.order_status import OrderStatus
from application.pay_order_use_case import PayOrderUseCase
from infrastructure.in_memory_order_repository import InMemoryOrderRepository
from infrastructure.fake_payment_gateway import FakePaymentGateway


class TestPayOrderUseCase(unittest.TestCase):
    """Тесты для PayOrderUseCase"""

    def setUp(self):
        """Настройка перед каждым тестом"""
        self.order_repository = InMemoryOrderRepository()
        self.payment_gateway = FakePaymentGateway(should_succeed=True)
        self.use_case = PayOrderUseCase(
            self.order_repository,
            self.payment_gateway
        )

    def test_successful_payment(self):
        """Тест успешной оплаты корректного заказа"""
        # Создаем заказ с товарами
        order = Order("order-1")
        line1 = OrderLine(
            product_id="prod-1",
            product_name="Товар 1",
            price=Money(Decimal("100.00")),
            quantity=2
        )
        line2 = OrderLine(
            product_id="prod-2",
            product_name="Товар 2",
            price=Money(Decimal("50.00")),
            quantity=1
        )
        order.add_line(line1)
        order.add_line(line2)
        
        # Сохраняем заказ
        self.order_repository.save(order)
        
        # Выполняем оплату
        result = self.use_case.execute("order-1")
        
        # Проверяем результат
        self.assertTrue(result.success)
        self.assertEqual(result.order_id, "order-1")
        
        # Проверяем, что заказ оплачен
        paid_order = self.order_repository.get_by_id("order-1")
        self.assertEqual(paid_order.status, OrderStatus.PAID)
        
        # Проверяем, что платеж был вызван
        charges = self.payment_gateway.get_charges()
        self.assertEqual(len(charges), 1)
        self.assertEqual(charges[0][0], "order-1")
        self.assertEqual(charges[0][1].amount, Decimal("250.00"))

    def test_payment_empty_order(self):
        """Тест ошибки при оплате пустого заказа"""
        # Создаем пустой заказ
        order = Order("order-empty")
        self.order_repository.save(order)
        
        # Пытаемся оплатить
        result = self.use_case.execute("order-empty")
        
        # Проверяем, что оплата не прошла
        self.assertFalse(result.success)
        self.assertIn("пустой", result.message.lower())
        
        # Проверяем, что заказ не оплачен
        order_after = self.order_repository.get_by_id("order-empty")
        self.assertEqual(order_after.status, OrderStatus.CREATED)
        
        # Проверяем, что платеж не был вызван
        charges = self.payment_gateway.get_charges()
        self.assertEqual(len(charges), 0)

    def test_double_payment_error(self):
        """Тест ошибки при повторной оплате"""
        # Создаем и оплачиваем заказ
        order = Order("order-2")
        line = OrderLine(
            product_id="prod-1",
            product_name="Товар 1",
            price=Money(Decimal("100.00")),
            quantity=1
        )
        order.add_line(line)
        self.order_repository.save(order)
        
        # Первая оплата должна быть успешной
        result1 = self.use_case.execute("order-2")
        self.assertTrue(result1.success)
        
        # Вторая оплата должна провалиться
        result2 = self.use_case.execute("order-2")
        self.assertFalse(result2.success)
        self.assertIn("уже оплачен", result2.message.lower() or "оплачен" in result2.message.lower())
        
        # Проверяем, что платеж был вызван только один раз
        charges = self.payment_gateway.get_charges()
        self.assertEqual(len(charges), 1)

    def test_cannot_modify_order_after_payment(self):
        """Тест невозможности изменения заказа после оплаты"""
        # Создаем и оплачиваем заказ
        order = Order("order-3")
        line = OrderLine(
            product_id="prod-1",
            product_name="Товар 1",
            price=Money(Decimal("100.00")),
            quantity=1
        )
        order.add_line(line)
        self.order_repository.save(order)
        
        # Оплачиваем заказ
        result = self.use_case.execute("order-3")
        self.assertTrue(result.success)
        
        # Загружаем заказ из репозитория
        paid_order = self.order_repository.get_by_id("order-3")
        
        # Пытаемся добавить строку после оплаты
        new_line = OrderLine(
            product_id="prod-2",
            product_name="Товар 2",
            price=Money(Decimal("50.00")),
            quantity=1
        )
        with self.assertRaises(ValueError) as context:
            paid_order.add_line(new_line)
        self.assertIn("изменять", str(context.exception).lower())
        
        # Пытаемся удалить строку после оплаты
        with self.assertRaises(ValueError) as context:
            paid_order.remove_line("prod-1")
        self.assertIn("изменять", str(context.exception).lower())

    def test_total_amount_calculation(self):
        """Тест корректного расчёта итоговой суммы"""
        # Создаем заказ с несколькими товарами
        order = Order("order-4")
        line1 = OrderLine(
            product_id="prod-1",
            product_name="Товар 1",
            price=Money(Decimal("100.00")),
            quantity=3
        )
        line2 = OrderLine(
            product_id="prod-2",
            product_name="Товар 2",
            price=Money(Decimal("75.50")),
            quantity=2
        )
        line3 = OrderLine(
            product_id="prod-3",
            product_name="Товар 3",
            price=Money(Decimal("25.25")),
            quantity=4
        )
        order.add_line(line1)
        order.add_line(line2)
        order.add_line(line3)
        
        # Проверяем расчет суммы
        total = order.get_total()
        expected_total = Decimal("100.00") * 3 + Decimal("75.50") * 2 + Decimal("25.25") * 4
        self.assertEqual(total.amount, expected_total)
        # 100 * 3 + 75.50 * 2 + 25.25 * 4 = 300 + 151 + 101 = 552
        self.assertEqual(total.amount, Decimal("552.00"))
        
        # Сохраняем и оплачиваем
        self.order_repository.save(order)
        result = self.use_case.execute("order-4")
        
        # Проверяем, что платеж был вызван с правильной суммой
        self.assertTrue(result.success)
        charges = self.payment_gateway.get_charges()
        self.assertEqual(len(charges), 1)
        self.assertEqual(charges[0][1].amount, Decimal("552.00"))

    def test_order_not_found(self):
        """Тест обработки случая, когда заказ не найден"""
        result = self.use_case.execute("non-existent-order")
        
        self.assertFalse(result.success)
        self.assertIn("не найден", result.message.lower())
        
        # Проверяем, что платеж не был вызван
        charges = self.payment_gateway.get_charges()
        self.assertEqual(len(charges), 0)

    def test_payment_gateway_failure(self):
        """Тест обработки неудачного платежа через шлюз"""
        # Создаем шлюз, который всегда возвращает ошибку
        failing_gateway = FakePaymentGateway(should_succeed=False)
        use_case = PayOrderUseCase(self.order_repository, failing_gateway)
        
        # Создаем заказ
        order = Order("order-5")
        line = OrderLine(
            product_id="prod-1",
            product_name="Товар 1",
            price=Money(Decimal("100.00")),
            quantity=1
        )
        order.add_line(line)
        self.order_repository.save(order)
        
        # Пытаемся оплатить
        result = use_case.execute("order-5")
        
        # Проверяем, что оплата не прошла
        self.assertFalse(result.success)
        self.assertIn("не прошел", result.message.lower())
        
        # Проверяем, что заказ не был оплачен
        order_after = self.order_repository.get_by_id("order-5")
        self.assertEqual(order_after.status, OrderStatus.CREATED)


if __name__ == "__main__":
    unittest.main()

