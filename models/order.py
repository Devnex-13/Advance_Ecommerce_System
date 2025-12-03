"""
Order model for purchase management
"""
from typing import List, Optional, Dict
from decimal import Decimal
from enum import Enum
from datetime import datetime
from ..core.base import BaseEntity
from .cart import CartItem


class OrderStatus(Enum):
    """Order status enumeration"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class OrderItem:
    """Order item representing a purchased product"""
    
    def __init__(
        self,
        product_id: str,
        product_name: str,
        quantity: int,
        price: Decimal,
        subtotal: Decimal
    ):
        self._product_id = product_id
        self._product_name = product_name
        self._quantity = quantity
        self._price = price
        self._subtotal = subtotal
    
    @property
    def product_id(self) -> str:
        return self._product_id
    
    @property
    def product_name(self) -> str:
        return self._product_name
    
    @property
    def quantity(self) -> int:
        return self._quantity
    
    @property
    def price(self) -> Decimal:
        return self._price
    
    @property
    def subtotal(self) -> Decimal:
        return self._subtotal
    
    def __repr__(self) -> str:
        return f"OrderItem(product={self._product_name}, quantity={self._quantity}, subtotal={self._subtotal})"


class Order(BaseEntity):
    """Order entity for completed purchases"""
    
    def __init__(
        self,
        user_id: str,
        items: List[OrderItem],
        subtotal: Decimal,
        tax: Decimal = Decimal("0.00"),
        shipping: Decimal = Decimal("0.00"),
        discount: Decimal = Decimal("0.00"),
        order_id: Optional[str] = None
    ):
        super().__init__(order_id)
        self._user_id = user_id
        self._items = items
        self._subtotal = subtotal
        self._tax = tax
        self._shipping = shipping
        self._discount = discount
        self._status = OrderStatus.PENDING
        self._payment_method: Optional[str] = None
        self._shipping_address: Optional[str] = None
        self._tracking_number: Optional[str] = None
        self._notes: Optional[str] = None
    
    @property
    def user_id(self) -> str:
        return self._user_id
    
    @property
    def items(self) -> List[OrderItem]:
        return self._items.copy()
    
    @property
    def subtotal(self) -> Decimal:
        return self._subtotal
    
    @property
    def tax(self) -> Decimal:
        return self._tax
    
    @tax.setter
    def tax(self, value: Decimal) -> None:
        if value < 0:
            raise ValueError("Tax cannot be negative")
        self._tax = value
        self.touch()
    
    @property
    def shipping(self) -> Decimal:
        return self._shipping
    
    @shipping.setter
    def shipping(self, value: Decimal) -> None:
        if value < 0:
            raise ValueError("Shipping cannot be negative")
        self._shipping = value
        self.touch()
    
    @property
    def discount(self) -> Decimal:
        return self._discount
    
    @discount.setter
    def discount(self, value: Decimal) -> None:
        if value < 0:
            raise ValueError("Discount cannot be negative")
        self._discount = value
        self.touch()
    
    @property
    def total(self) -> Decimal:
        """Calculate total order amount"""
        return self._subtotal + self._tax + self._shipping - self._discount
    
    @property
    def status(self) -> OrderStatus:
        return self._status
    
    @status.setter
    def status(self, value: OrderStatus) -> None:
        self._status = value
        self.touch()
    
    @property
    def payment_method(self) -> Optional[str]:
        return self._payment_method
    
    @payment_method.setter
    def payment_method(self, value: Optional[str]) -> None:
        self._payment_method = value
        self.touch()
    
    @property
    def shipping_address(self) -> Optional[str]:
        return self._shipping_address
    
    @shipping_address.setter
    def shipping_address(self, value: Optional[str]) -> None:
        self._shipping_address = value
        self.touch()
    
    @property
    def tracking_number(self) -> Optional[str]:
        return self._tracking_number
    
    @tracking_number.setter
    def tracking_number(self, value: Optional[str]) -> None:
        self._tracking_number = value
        self.touch()
    
    @property
    def notes(self) -> Optional[str]:
        return self._notes
    
    @notes.setter
    def notes(self, value: Optional[str]) -> None:
        self._notes = value
        self.touch()
    
    def can_be_cancelled(self) -> bool:
        """Check if order can be cancelled"""
        return self._status in [OrderStatus.PENDING, OrderStatus.CONFIRMED]
    
    def cancel(self) -> bool:
        """Cancel the order"""
        if self.can_be_cancelled():
            self._status = OrderStatus.CANCELLED
            self.touch()
            return True
        return False
    
    def get_validation_errors(self) -> list:
        """Validate order"""
        errors = []
        
        if not self._user_id:
            errors.append("User ID is required")
        
        if not self._items:
            errors.append("Order must have at least one item")
        
        if self._subtotal < 0:
            errors.append("Subtotal cannot be negative")
        
        return errors
    
    def __repr__(self) -> str:
        return f"Order(id={self.id}, user_id={self._user_id}, status={self._status.value}, total={self.total})"

