# Система оплаты заказа (DDD)

Простая система оплаты заказа с разделением по слоям и доменной моделью на Python.

## Структура проекта

Проект организован по принципам Domain-Driven Design (DDD) с четким разделением на слои:

```
tp_7_ddd/
├── domain/                    # Доменный слой
│   ├── order.py              # Сущность Order
│   ├── order_line.py         # OrderLine (часть агрегата)
│   ├── money.py              # Value Object Money
│   ├── order_status.py       # Перечисление статусов
│   └── interfaces/           # Интерфейсы
│       ├── order_repository.py
│       └── payment_gateway.py
├── application/              # Слой приложения
│   └── pay_order_use_case.py # Use-case оплаты заказа
├── infrastructure/           # Инфраструктурный слой
│   ├── in_memory_order_repository.py
│   └── fake_payment_gateway.py
└── tests/                    # Тесты
    └── test_pay_order_use_case.py
```

## Доменная модель

### Order (Сущность)
Агрегат заказа, содержащий:
- ID заказа
- Список строк заказа (OrderLine)
- Статус заказа (OrderStatus)

### OrderLine (Часть агрегата)
Строка заказа с информацией о товаре:
- ID продукта
- Название продукта
- Цена (Money)
- Количество

### Money (Value Object)
Представление денежной суммы:
- Сумма (Decimal)
- Валюта (по умолчанию RUB)

### OrderStatus (Перечисление)
Статусы заказа:
- CREATED - создан
- PAID - оплачен
- CANCELLED - отменен

## Инварианты

1. Нельзя оплатить пустой заказ
2. Нельзя оплатить заказ повторно
3. После оплаты нельзя менять строки заказа
4. Итоговая сумма равна сумме строк

## Использование

```python
from domain.order import Order
from domain.order_line import OrderLine
from domain.money import Money
from decimal import Decimal
from application.pay_order_use_case import PayOrderUseCase
from infrastructure.in_memory_order_repository import InMemoryOrderRepository
from infrastructure.fake_payment_gateway import FakePaymentGateway

# Создаем зависимости
order_repository = InMemoryOrderRepository()
payment_gateway = FakePaymentGateway()
use_case = PayOrderUseCase(order_repository, payment_gateway)

# Создаем заказ
order = Order("order-1")
line = OrderLine(
    product_id="prod-1",
    product_name="Товар 1",
    price=Money(Decimal("100.00")),
    quantity=2
)
order.add_line(line)
order_repository.save(order)

# Оплачиваем заказ
result = use_case.execute("order-1")
print(f"Успех: {result.success}, Сообщение: {result.message}")
```

## Запуск тестов

```bash
python -m pytest tests/
# или
python -m unittest discover tests
```

## Тесты

Проект включает тесты для всех требуемых сценариев:

1. ✅ Успешная оплата корректного заказа
2. ✅ Ошибка при оплате пустого заказа
3. ✅ Ошибка при повторной оплате
4. ✅ Невозможность изменения заказа после оплаты
5. ✅ Корректный расчёт итоговой суммы
6. ✅ Обработка случая, когда заказ не найден
7. ✅ Обработка неудачного платежа через шлюз

## Требования

- Python 3.7+
- Стандартная библиотека Python (не требуются внешние зависимости)

