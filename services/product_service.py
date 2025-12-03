"""
Product service for product management
"""
from typing import Optional, List
from decimal import Decimal
from ..models.product import Product, ProductStatus
from ..models.category import Category
from ..core.base import BaseRepository


class ProductService:
    """Service for product operations"""
    
    def __init__(
        self,
        product_repository: BaseRepository,
        category_repository: BaseRepository
    ):
        self._product_repository = product_repository
        self._category_repository = category_repository
    
    def create_product(
        self,
        name: str,
        price: Decimal,
        category_id: str,
        description: Optional[str] = None,
        stock_quantity: int = 0,
        **kwargs
    ) -> Product:
        """Create a new product"""
        # Validate category exists
        category = self._category_repository.find_by_id(category_id)
        if not category or not isinstance(category, Category):
            raise ValueError("Category not found")
        
        if not category.is_active:
            raise ValueError("Category is not active")
        
        # Create product
        product = Product(
            name=name,
            price=price,
            category_id=category_id,
            description=description,
            stock_quantity=stock_quantity,
            **kwargs
        )
        
        if not product.validate():
            errors = product.get_validation_errors()
            raise ValueError(f"Validation failed: {', '.join(errors)}")
        
        if self._product_repository.save(product):
            return product
        
        raise RuntimeError("Failed to save product")
    
    def get_product(self, product_id: str) -> Optional[Product]:
        """Get product by ID"""
        product = self._product_repository.find_by_id(product_id)
        return product if isinstance(product, Product) else None
    
    def get_all_products(self, active_only: bool = False) -> List[Product]:
        """Get all products"""
        products = self._product_repository.find_all()
        result = [p for p in products if isinstance(p, Product)]
        
        if active_only:
            result = [p for p in result if p.status == ProductStatus.ACTIVE]
        
        return result
    
    def get_products_by_category(
        self,
        category_id: str,
        active_only: bool = True
    ) -> List[Product]:
        """Get products by category"""
        products = self.get_all_products(active_only)
        return [p for p in products if p.category_id == category_id]
    
    def update_product(
        self,
        product_id: str,
        **kwargs
    ) -> Optional[Product]:
        """Update product"""
        product = self.get_product(product_id)
        if not product:
            return None
        
        # Update allowed fields
        allowed_fields = [
            'name', 'price', 'description', 'stock_quantity',
            'status', 'image_url', 'weight', 'dimensions'
        ]
        
        for field, value in kwargs.items():
            if field in allowed_fields and hasattr(product, field):
                setattr(product, field, value)
        
        if not product.validate():
            errors = product.get_validation_errors()
            raise ValueError(f"Validation failed: {', '.join(errors)}")
        
        if self._product_repository.save(product):
            return product
        
        return None
    
    def delete_product(self, product_id: str) -> bool:
        """Delete product (soft delete by setting status)"""
        product = self.get_product(product_id)
        if not product:
            return False
        
        product.status = ProductStatus.DISCONTINUED
        return self._product_repository.save(product)
    
    def search_products(self, query: str) -> List[Product]:
        """Search products by name or description"""
        products = self.get_all_products(active_only=True)
        query_lower = query.lower()
        
        return [
            p for p in products
            if query_lower in p.name.lower() or
            (p.description and query_lower in p.description.lower())
        ]

