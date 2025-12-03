"""
Database models for SQLAlchemy
"""
from datetime import datetime
from decimal import Decimal
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Numeric, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from ecommerce.database import db
from ecommerce.models.user import UserRole
from ecommerce.models.product import ProductStatus
from ecommerce.models.order import OrderStatus
import enum


class UserModel(db.Model):
    """User database model"""
    __tablename__ = 'users'
    
    id = Column(String(36), primary_key=True)
    username = Column(String(80), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.CUSTOMER, nullable=False)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    phone = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    last_login = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # Relationships
    carts = relationship('CartModel', back_populates='user', cascade='all, delete-orphan')
    orders = relationship('OrderModel', back_populates='user', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.username}>'


class CategoryModel(db.Model):
    """Category database model"""
    __tablename__ = 'categories'
    
    id = Column(String(36), primary_key=True)
    name = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=True)
    parent_category_id = Column(String(36), ForeignKey('categories.id'), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # Relationships
    products = relationship('ProductModel', back_populates='category', cascade='all, delete-orphan')
    parent = relationship('CategoryModel', remote_side=[id], backref='children')
    
    def __repr__(self):
        return f'<Category {self.name}>'


class ProductModel(db.Model):
    """Product database model"""
    __tablename__ = 'products'
    
    id = Column(String(36), primary_key=True)
    name = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    category_id = Column(String(36), ForeignKey('categories.id'), nullable=False, index=True)
    sku = Column(String(50), unique=True, nullable=True, index=True)
    stock_quantity = Column(Integer, default=0, nullable=False)
    status = Column(SQLEnum(ProductStatus), default=ProductStatus.ACTIVE, nullable=False)
    image_url = Column(String(500), nullable=True)
    weight = Column(Numeric(10, 2), nullable=True)
    dimensions = Column(String(100), nullable=True)
    rating = Column(Numeric(3, 2), nullable=True)
    review_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # Relationships
    category = relationship('CategoryModel', back_populates='products')
    cart_items = relationship('CartItemModel', back_populates='product', cascade='all, delete-orphan')
    order_items = relationship('OrderItemModel', back_populates='product', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Product {self.name}>'


class CartModel(db.Model):
    """Cart database model"""
    __tablename__ = 'carts'
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey('users.id'), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # Relationships
    user = relationship('UserModel', back_populates='carts')
    items = relationship('CartItemModel', back_populates='cart', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Cart {self.id} for User {self.user_id}>'


class CartItemModel(db.Model):
    """Cart item database model"""
    __tablename__ = 'cart_items'
    
    id = Column(String(36), primary_key=True)
    cart_id = Column(String(36), ForeignKey('carts.id'), nullable=False, index=True)
    product_id = Column(String(36), ForeignKey('products.id'), nullable=False, index=True)
    quantity = Column(Integer, nullable=False, default=1)
    price = Column(Numeric(10, 2), nullable=False)
    added_at = Column(DateTime, default=datetime.now, nullable=False)
    
    # Relationships
    cart = relationship('CartModel', back_populates='items')
    product = relationship('ProductModel', back_populates='cart_items')
    
    def __repr__(self):
        return f'<CartItem {self.id} - Product {self.product_id}>'


class OrderModel(db.Model):
    """Order database model"""
    __tablename__ = 'orders'
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey('users.id'), nullable=False, index=True)
    subtotal = Column(Numeric(10, 2), nullable=False)
    tax = Column(Numeric(10, 2), default=0.00, nullable=False)
    shipping = Column(Numeric(10, 2), default=0.00, nullable=False)
    discount = Column(Numeric(10, 2), default=0.00, nullable=False)
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.PENDING, nullable=False)
    payment_method = Column(String(50), nullable=True)
    shipping_address = Column(Text, nullable=True)
    tracking_number = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # Relationships
    user = relationship('UserModel', back_populates='orders')
    items = relationship('OrderItemModel', back_populates='order', cascade='all, delete-orphan')
    
    @property
    def total(self):
        """Calculate total order amount"""
        return float(self.subtotal) + float(self.tax) + float(self.shipping) - float(self.discount)
    
    def __repr__(self):
        return f'<Order {self.id} - Status: {self.status}>'


class OrderItemModel(db.Model):
    """Order item database model"""
    __tablename__ = 'order_items'
    
    id = Column(String(36), primary_key=True)
    order_id = Column(String(36), ForeignKey('orders.id'), nullable=False, index=True)
    product_id = Column(String(36), ForeignKey('products.id'), nullable=False, index=True)
    product_name = Column(String(200), nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    subtotal = Column(Numeric(10, 2), nullable=False)
    
    # Relationships
    order = relationship('OrderModel', back_populates='items')
    product = relationship('ProductModel', back_populates='order_items')
    
    def __repr__(self):
        return f'<OrderItem {self.id} - {self.product_name}>'

