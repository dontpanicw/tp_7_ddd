"""Интерфейсы для доменного слоя"""
from domain.interfaces.order_repository import OrderRepository
from domain.interfaces.payment_gateway import PaymentGateway

__all__ = ["OrderRepository", "PaymentGateway"]

