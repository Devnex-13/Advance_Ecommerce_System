"""
Order service for order management
"""
from typing import Optional, List
from decimal import Decimal
from ..models.order import Order, OrderItem, OrderStatus
from ..models.cart import Cart
from ..models.product import Product
from ..core.base import BaseRepository
from ..services.payment import PaymentProcessor


class OrderService:
    """Service for order operations"""
    
    def __init__(
        self,
        order_repository: BaseRepository,
        cart_repository: BaseRepository,
        product_repository: BaseRepository
    ):
        self._order_repository = order_repository
        self._cart_repository = cart_repository
        self._product_repository = product_repository
    
    def create_order_from_cart(
        self,
        user_id: str,
        payment_method: str,
        payment_info: dict,
        shipping_address: Optional[str] = None,
        tax_rate: Decimal = Decimal("0.10"),  # 10% tax
        shipping_cost: Decimal = Decimal("5.00")
    ) -> Optional[Order]:
        """Create order from shopping cart"""
        # Get cart
        carts = self._cart_repository.find_all()
        cart = None
        for c in carts:
            if isinstance(c, Cart) and c.user_id == user_id:
                cart = c
                break
        
        if not cart or cart.is_empty():
            raise ValueError("Cart is empty")
        
        # Validate stock and create order items
        order_items = []
        for cart_item in cart.items:
            product = self._product_repository.find_by_id(cart_item.product_id)
            if not product or not isinstance(product, Product):
                raise ValueError(f"Product {cart_item.product_id} not found")
            
            if not product.is_available():
                raise ValueError(f"Product {product.name} is not available")
            
            if cart_item.quantity > product.stock_quantity:
                raise ValueError(
                    f"Insufficient stock for {product.name}. "
                    f"Available: {product.stock_quantity}, Requested: {cart_item.quantity}"
                )
            
            order_items.append(OrderItem(
                product_id=product.id,
                product_name=product.name,
                quantity=cart_item.quantity,
                price=cart_item.price,
                subtotal=cart_item.subtotal
            ))
        
        # Calculate totals
        subtotal = cart.total_amount
        tax = subtotal * tax_rate
        shipping = shipping_cost
        discount = Decimal("0.00")  # Can be calculated based on promotions
        total = subtotal + tax + shipping - discount
        
        # Process payment
        payment_success = PaymentProcessor.process_payment(
            payment_method,
            total,
            payment_info
        )
        
        if not payment_success:
            raise ValueError("Payment processing failed")
        
        # Create order
        order = Order(
            user_id=user_id,
            items=order_items,
            subtotal=subtotal,
            tax=tax,
            shipping=shipping,
            discount=discount
        )
        order.payment_method = payment_method
        order.shipping_address = shipping_address
        order.status = OrderStatus.CONFIRMED
        
        # Reduce stock
        for cart_item in cart.items:
            product = self._product_repository.find_by_id(cart_item.product_id)
            if product and isinstance(product, Product):
                product.reduce_stock(cart_item.quantity)
                self._product_repository.save(product)
        
        # Save order and clear cart
        if self._order_repository.save(order):
            cart.clear()
            self._cart_repository.save(cart)
            return order
        
        return None
    
    def get_order(self, order_id: str) -> Optional[Order]:
        """Get order by ID"""
        order = self._order_repository.find_by_id(order_id)
        return order if isinstance(order, Order) else None
    
    def get_user_orders(self, user_id: str) -> List[Order]:
        """Get all orders for a user"""
        orders = self._order_repository.find_all()
        return [
            order for order in orders
            if isinstance(order, Order) and order.user_id == user_id
        ]
    
    def update_order_status(
        self,
        order_id: str,
        status: OrderStatus
    ) -> bool:
        """Update order status"""
        order = self.get_order(order_id)
        if not order:
            return False
        
        order.status = status
        if status == OrderStatus.SHIPPED:
            # Generate tracking number (simplified)
            order.tracking_number = f"TRACK-{order.id[:8].upper()}"
        
        return self._order_repository.save(order)
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order"""
        order = self.get_order(order_id)
        if not order:
            return False
        
        if not order.can_be_cancelled():
            raise ValueError("Order cannot be cancelled")
        
        # Restore stock
        for item in order.items:
            product = self._product_repository.find_by_id(item.product_id)
            if product and isinstance(product, Product):
                product.increase_stock(item.quantity)
                self._product_repository.save(product)
        
        return order.cancel() and self._order_repository.save(order)

