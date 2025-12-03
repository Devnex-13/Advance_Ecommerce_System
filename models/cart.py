"""
Shopping cart model with item management
"""
from typing import Dict, List, Optional
from decimal import Decimal
from datetime import datetime
from ..core.base import BaseEntity, BaseObservable


class CartItem:
    """Cart item representing a product in the cart"""
    
    def __init__(self, product_id: str, quantity: int, price: Decimal):
        self._product_id = product_id
        self._quantity = quantity
        self._price = price
        self._added_at = datetime.now()
    
    @property
    def product_id(self) -> str:
        return self._product_id
    
    @property
    def quantity(self) -> int:
        return self._quantity
    
    @quantity.setter
    def quantity(self, value: int) -> None:
        if value < 0:
            raise ValueError("Quantity cannot be negative")
        self._quantity = value
    
    @property
    def price(self) -> Decimal:
        return self._price
    
    @price.setter
    def price(self, value: Decimal) -> None:
        if value < 0:
            raise ValueError("Price cannot be negative")
        self._price = value
    
    @property
    def subtotal(self) -> Decimal:
        """Calculate subtotal for this item"""
        return self._price * self._quantity
    
    @property
    def added_at(self) -> datetime:
        return self._added_at
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, CartItem):
            return False
        return self._product_id == other._product_id
    
    def __hash__(self) -> int:
        return hash(self._product_id)
    
    def __repr__(self) -> str:
        return f"CartItem(product_id={self._product_id}, quantity={self._quantity}, price={self._price})"


class Cart(BaseEntity, BaseObservable):
    """Shopping cart with observer pattern for notifications"""
    
    def __init__(self, user_id: str, cart_id: Optional[str] = None):
        super().__init__(cart_id)
        BaseObservable.__init__(self)
        self._user_id = user_id
        self._items: Dict[str, CartItem] = {}
    
    @property
    def user_id(self) -> str:
        return self._user_id
    
    @property
    def items(self) -> List[CartItem]:
        """Get all cart items as a list"""
        return list(self._items.values())
    
    @property
    def item_count(self) -> int:
        """Get total number of items in cart"""
        return sum(item.quantity for item in self._items.values())
    
    @property
    def total_amount(self) -> Decimal:
        """Calculate total cart amount"""
        return sum(item.subtotal for item in self._items.values())
    
    def add_item(self, product_id: str, quantity: int, price: Decimal) -> bool:
        """Add item to cart or update quantity if exists"""
        if quantity <= 0:
            return False
        
        if product_id in self._items:
            # Update existing item
            existing_item = self._items[product_id]
            existing_item.quantity += quantity
            existing_item.price = price  # Update price in case it changed
        else:
            # Add new item
            self._items[product_id] = CartItem(product_id, quantity, price)
        
        self.touch()
        self.notify("item_added", {
            "product_id": product_id,
            "quantity": quantity,
            "cart_total": float(self.total_amount)
        })
        return True
    
    def remove_item(self, product_id: str) -> bool:
        """Remove item from cart"""
        if product_id in self._items:
            del self._items[product_id]
            self.touch()
            self.notify("item_removed", {
                "product_id": product_id,
                "cart_total": float(self.total_amount)
            })
            return True
        return False
    
    def update_item_quantity(self, product_id: str, quantity: int) -> bool:
        """Update quantity of an item"""
        if product_id not in self._items:
            return False
        
        if quantity <= 0:
            return self.remove_item(product_id)
        
        self._items[product_id].quantity = quantity
        self.touch()
        self.notify("item_updated", {
            "product_id": product_id,
            "quantity": quantity,
            "cart_total": float(self.total_amount)
        })
        return True
    
    def get_item(self, product_id: str) -> Optional[CartItem]:
        """Get cart item by product ID"""
        return self._items.get(product_id)
    
    def clear(self) -> None:
        """Clear all items from cart"""
        self._items.clear()
        self.touch()
        self.notify("cart_cleared", {"cart_total": 0.0})
    
    def is_empty(self) -> bool:
        """Check if cart is empty"""
        return len(self._items) == 0
    
    def get_validation_errors(self) -> list:
        """Validate cart"""
        errors = []
        
        if not self._user_id:
            errors.append("User ID is required")
        
        return errors
    
    def __repr__(self) -> str:
        return f"Cart(id={self.id}, user_id={self._user_id}, items={len(self._items)}, total={self.total_amount})"

