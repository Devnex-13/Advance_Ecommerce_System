"""
Product model with advanced features
"""
from typing import Optional, List
from decimal import Decimal
from enum import Enum
from ..core.base import BaseEntity


class ProductStatus(Enum):
    """Product status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    OUT_OF_STOCK = "out_of_stock"
    DISCONTINUED = "discontinued"


class Product(BaseEntity):
    """Product entity with inventory management"""
    
    def __init__(
        self,
        name: str,
        price: Decimal,
        category_id: str,
        description: Optional[str] = None,
        sku: Optional[str] = None,
        stock_quantity: int = 0,
        status: ProductStatus = ProductStatus.ACTIVE,
        image_url: Optional[str] = None,
        weight: Optional[Decimal] = None,
        dimensions: Optional[str] = None,
        product_id: Optional[str] = None
    ):
        super().__init__(product_id)
        self._name = name
        self._price = price
        self._category_id = category_id
        self._description = description
        self._sku = sku or f"SKU-{self.id[:8].upper()}"
        self._stock_quantity = stock_quantity
        self._status = status
        self._image_url = image_url
        self._weight = weight
        self._dimensions = dimensions
        self._rating: Optional[float] = None
        self._review_count: int = 0
    
    @property
    def name(self) -> str:
        return self._name
    
    @name.setter
    def name(self, value: str) -> None:
        self._name = value
        self.touch()
    
    @property
    def price(self) -> Decimal:
        return self._price
    
    @price.setter
    def price(self, value: Decimal) -> None:
        if value < 0:
            raise ValueError("Price cannot be negative")
        self._price = value
        self.touch()
    
    @property
    def category_id(self) -> str:
        return self._category_id
    
    @category_id.setter
    def category_id(self, value: str) -> None:
        self._category_id = value
        self.touch()
    
    @property
    def description(self) -> Optional[str]:
        return self._description
    
    @description.setter
    def description(self, value: Optional[str]) -> None:
        self._description = value
        self.touch()
    
    @property
    def sku(self) -> str:
        return self._sku
    
    @property
    def stock_quantity(self) -> int:
        return self._stock_quantity
    
    @stock_quantity.setter
    def stock_quantity(self, value: int) -> None:
        if value < 0:
            raise ValueError("Stock quantity cannot be negative")
        self._stock_quantity = value
        self._update_status_based_on_stock()
        self.touch()
    
    @property
    def status(self) -> ProductStatus:
        return self._status
    
    @status.setter
    def status(self, value: ProductStatus) -> None:
        self._status = value
        self.touch()
    
    @property
    def image_url(self) -> Optional[str]:
        return self._image_url
    
    @image_url.setter
    def image_url(self, value: Optional[str]) -> None:
        self._image_url = value
        self.touch()
    
    @property
    def weight(self) -> Optional[Decimal]:
        return self._weight
    
    @property
    def dimensions(self) -> Optional[str]:
        return self._dimensions
    
    @property
    def rating(self) -> Optional[float]:
        return self._rating
    
    @property
    def review_count(self) -> int:
        return self._review_count
    
    def _update_status_based_on_stock(self) -> None:
        """Update product status based on stock quantity"""
        if self._stock_quantity == 0 and self._status == ProductStatus.ACTIVE:
            self._status = ProductStatus.OUT_OF_STOCK
    
    def is_available(self) -> bool:
        """Check if product is available for purchase"""
        return (
            self._status == ProductStatus.ACTIVE and
            self._stock_quantity > 0
        )
    
    def reduce_stock(self, quantity: int) -> bool:
        """Reduce stock quantity"""
        if quantity <= 0:
            return False
        if self._stock_quantity < quantity:
            return False
        self._stock_quantity -= quantity
        self._update_status_based_on_stock()
        self.touch()
        return True
    
    def increase_stock(self, quantity: int) -> None:
        """Increase stock quantity"""
        if quantity > 0:
            self._stock_quantity += quantity
            if self._status == ProductStatus.OUT_OF_STOCK and self._stock_quantity > 0:
                self._status = ProductStatus.ACTIVE
            self.touch()
    
    def update_rating(self, new_rating: float, review_count: int) -> None:
        """Update product rating"""
        self._rating = new_rating
        self._review_count = review_count
        self.touch()
    
    def get_validation_errors(self) -> list:
        """Validate product data"""
        errors = []
        
        if not self._name or len(self._name.strip()) < 2:
            errors.append("Product name must be at least 2 characters")
        
        if self._price < 0:
            errors.append("Price cannot be negative")
        
        if not self._category_id:
            errors.append("Category ID is required")
        
        if self._stock_quantity < 0:
            errors.append("Stock quantity cannot be negative")
        
        return errors
    
    def __repr__(self) -> str:
        return f"Product(id={self.id}, name={self._name}, price={self._price}, stock={self._stock_quantity})"

