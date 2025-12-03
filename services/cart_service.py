"""
Shopping cart service with business logic
"""
from typing import Optional, List
from decimal import Decimal
from ..models.cart import Cart, CartItem
from ..models.product import Product
from ..core.base import BaseRepository
from ..core.interfaces import Observer


class CartObserver(Observer):
    """Observer for cart events"""
    
    def update(self, subject: Cart, event: str, data: dict) -> None:
        """Handle cart events"""
        if event == "item_added":
            print(f"✓ Added {data.get('quantity', 0)} item(s) to cart")
        elif event == "item_removed":
            print(f"✓ Removed item from cart")
        elif event == "item_updated":
            print(f"✓ Updated cart item quantity")
        elif event == "cart_cleared":
            print(f"✓ Cart cleared")


class CartService:
    """Service for shopping cart operations"""
    
    def __init__(
        self,
        cart_repository: BaseRepository,
        product_repository: BaseRepository
    ):
        self._cart_repository = cart_repository
        self._product_repository = product_repository
        self._observer = CartObserver()
    
    def get_or_create_cart(self, user_id: str) -> Cart:
        """Get existing cart or create new one"""
        carts = self._cart_repository.find_all()
        for cart in carts:
            if isinstance(cart, Cart) and cart.user_id == user_id:
                cart.attach(self._observer)
                return cart
        
        # Create new cart
        cart = Cart(user_id)
        cart.attach(self._observer)
        self._cart_repository.save(cart)
        return cart
    
    def add_to_cart(
        self,
        user_id: str,
        product_id: str,
        quantity: int = 1
    ) -> bool:
        """Add product to cart"""
        # Get product
        product = self._product_repository.find_by_id(product_id)
        if not product or not isinstance(product, Product):
            raise ValueError("Product not found")
        
        if not product.is_available():
            raise ValueError("Product is not available")
        
        if quantity > product.stock_quantity:
            raise ValueError(f"Insufficient stock. Available: {product.stock_quantity}")
        
        # Get or create cart
        cart = self.get_or_create_cart(user_id)
        
        # Check if adding this quantity would exceed stock
        existing_item = cart.get_item(product_id)
        current_quantity = existing_item.quantity if existing_item else 0
        if current_quantity + quantity > product.stock_quantity:
            raise ValueError(f"Insufficient stock. Available: {product.stock_quantity}")
        
        # Add to cart
        success = cart.add_item(product_id, quantity, product.price)
        if success:
            self._cart_repository.save(cart)
        return success
    
    def remove_from_cart(self, user_id: str, product_id: str) -> bool:
        """Remove product from cart"""
        cart = self.get_or_create_cart(user_id)
        success = cart.remove_item(product_id)
        if success:
            self._cart_repository.save(cart)
        return success
    
    def update_cart_item(
        self,
        user_id: str,
        product_id: str,
        quantity: int
    ) -> bool:
        """Update cart item quantity"""
        if quantity <= 0:
            return self.remove_from_cart(user_id, product_id)
        
        # Check product availability
        product = self._product_repository.find_by_id(product_id)
        if not product or not isinstance(product, Product):
            raise ValueError("Product not found")
        
        if quantity > product.stock_quantity:
            raise ValueError(f"Insufficient stock. Available: {product.stock_quantity}")
        
        cart = self.get_or_create_cart(user_id)
        success = cart.update_item_quantity(product_id, quantity)
        if success:
            self._cart_repository.save(cart)
        return success
    
    def get_cart(self, user_id: str) -> Optional[Cart]:
        """Get user's cart"""
        carts = self._cart_repository.find_all()
        for cart in carts:
            if isinstance(cart, Cart) and cart.user_id == user_id:
                cart.attach(self._observer)
                return cart
        return None
    
    def clear_cart(self, user_id: str) -> bool:
        """Clear user's cart"""
        cart = self.get_or_create_cart(user_id)
        cart.clear()
        return self._cart_repository.save(cart)
    
    def get_cart_summary(self, user_id: str) -> dict:
        """Get cart summary"""
        cart = self.get_cart(user_id)
        if not cart or cart.is_empty():
            return {
                "item_count": 0,
                "total_amount": 0.0,
                "items": []
            }
        
        items_summary = []
        for item in cart.items:
            product = self._product_repository.find_by_id(item.product_id)
            product_name = product.name if product and isinstance(product, Product) else "Unknown"
            items_summary.append({
                "product_id": item.product_id,
                "product_name": product_name,
                "quantity": item.quantity,
                "price": float(item.price),
                "subtotal": float(item.subtotal)
            })
        
        return {
            "item_count": cart.item_count,
            "total_amount": float(cart.total_amount),
            "items": items_summary
        }

