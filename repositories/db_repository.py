"""
Database repository implementations
"""
from typing import Optional, List
from ecommerce.database import db
from ecommerce.core.interfaces import Identifiable, Repository
from ecommerce.models.db_models import (
    UserModel, CategoryModel, ProductModel, CartModel, 
    CartItemModel, OrderModel, OrderItemModel
)
from ecommerce.models.user import User, UserRole
from ecommerce.models.category import Category
from ecommerce.models.product import Product, ProductStatus
from ecommerce.models.cart import Cart, CartItem
from ecommerce.models.order import Order, OrderItem, OrderStatus
from decimal import Decimal
from datetime import datetime


class DatabaseRepository(Repository):
    """Base database repository"""
    
    def __init__(self, model_class):
        self.model_class = model_class
    
    def save(self, entity: Identifiable) -> bool:
        """Save entity to database"""
        try:
            # Convert entity to model
            model = self._entity_to_model(entity)
            db.session.merge(model)
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            print(f"Error saving entity: {e}")
            return False
    
    def find_by_id(self, entity_id: str) -> Optional[Identifiable]:
        """Find entity by ID"""
        model = self.model_class.query.get(entity_id)
        return self._model_to_entity(model) if model else None
    
    def find_all(self) -> List[Identifiable]:
        """Find all entities"""
        models = self.model_class.query.all()
        return [self._model_to_entity(m) for m in models if m]
    
    def delete(self, entity_id: str) -> bool:
        """Delete entity by ID"""
        try:
            model = self.model_class.query.get(entity_id)
            if model:
                db.session.delete(model)
                db.session.commit()
                return True
            return False
        except Exception as e:
            db.session.rollback()
            print(f"Error deleting entity: {e}")
            return False
    
    def exists(self, entity_id: str) -> bool:
        """Check if entity exists"""
        return self.model_class.query.get(entity_id) is not None
    
    def _entity_to_model(self, entity):
        """Convert entity to database model - to be implemented by subclasses"""
        raise NotImplementedError
    
    def _model_to_entity(self, model):
        """Convert database model to entity - to be implemented by subclasses"""
        raise NotImplementedError


class UserRepository(DatabaseRepository):
    """User database repository"""
    
    def __init__(self):
        super().__init__(UserModel)
    
    def find_by_username(self, username: str) -> Optional[User]:
        """Find user by username"""
        model = UserModel.query.filter_by(username=username).first()
        return self._model_to_entity(model) if model else None
    
    def find_by_email(self, email: str) -> Optional[User]:
        """Find user by email"""
        model = UserModel.query.filter_by(email=email).first()
        return self._model_to_entity(model) if model else None
    
    def _entity_to_model(self, entity: User) -> UserModel:
        """Convert User entity to UserModel"""
        model = UserModel.query.get(entity.id) or UserModel()
        model.id = entity.id
        model.username = entity.username
        model.email = entity.email
        model.password_hash = entity.password_hash
        model.role = entity.role
        model.first_name = entity.first_name
        model.last_name = entity.last_name
        model.phone = entity.phone
        model.address = entity.address
        model.is_active = entity.is_active
        model.last_login = entity.last_login
        model.created_at = entity.created_at
        model.updated_at = entity.updated_at
        return model
    
    def _model_to_entity(self, model: UserModel) -> User:
        """Convert UserModel to User entity"""
        if not model:
            return None
        return User(
            username=model.username,
            email=model.email,
            password_hash=model.password_hash,
            role=model.role,
            first_name=model.first_name,
            last_name=model.last_name,
            phone=model.phone,
            address=model.address,
            user_id=model.id
        )


class CategoryRepository(DatabaseRepository):
    """Category database repository"""
    
    def __init__(self):
        super().__init__(CategoryModel)
    
    def _entity_to_model(self, entity: Category) -> CategoryModel:
        """Convert Category entity to CategoryModel"""
        model = CategoryModel.query.get(entity.id) or CategoryModel()
        model.id = entity.id
        model.name = entity.name
        model.description = entity.description
        model.parent_category_id = entity.parent_category_id
        model.is_active = entity.is_active
        model.created_at = entity.created_at
        model.updated_at = entity.updated_at
        return model
    
    def _model_to_entity(self, model: CategoryModel) -> Category:
        """Convert CategoryModel to Category entity"""
        if not model:
            return None
        return Category(
            name=model.name,
            description=model.description,
            parent_category_id=model.parent_category_id,
            category_id=model.id
        )


class ProductRepository(DatabaseRepository):
    """Product database repository"""
    
    def __init__(self):
        super().__init__(ProductModel)
    
    def _entity_to_model(self, entity: Product) -> ProductModel:
        """Convert Product entity to ProductModel"""
        model = ProductModel.query.get(entity.id) or ProductModel()
        model.id = entity.id
        model.name = entity.name
        model.description = entity.description
        model.price = entity.price
        model.category_id = entity.category_id
        model.sku = entity.sku
        model.stock_quantity = entity.stock_quantity
        model.status = entity.status
        model.image_url = entity.image_url
        model.weight = entity.weight
        model.dimensions = entity.dimensions
        model.rating = entity.rating
        model.review_count = entity.review_count
        model.created_at = entity.created_at
        model.updated_at = entity.updated_at
        return model
    
    def _model_to_entity(self, model: ProductModel) -> Product:
        """Convert ProductModel to Product entity"""
        if not model:
            return None
        return Product(
            name=model.name,
            price=Decimal(str(model.price)),
            category_id=model.category_id,
            description=model.description,
            sku=model.sku,
            stock_quantity=model.stock_quantity,
            status=model.status,
            image_url=model.image_url,
            weight=Decimal(str(model.weight)) if model.weight else None,
            dimensions=model.dimensions,
            product_id=model.id
        )

