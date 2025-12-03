"""
Category service for category management
"""
from typing import Optional, List
from ..models.category import Category
from ..core.base import BaseRepository


class CategoryService:
    """Service for category operations"""
    
    def __init__(self, category_repository: BaseRepository):
        self._category_repository = category_repository
    
    def create_category(
        self,
        name: str,
        description: Optional[str] = None,
        parent_category_id: Optional[str] = None
    ) -> Category:
        """Create a new category"""
        # Validate parent category if provided
        if parent_category_id:
            parent = self._category_repository.find_by_id(parent_category_id)
            if not parent or not isinstance(parent, Category):
                raise ValueError("Parent category not found")
        
        category = Category(
            name=name,
            description=description,
            parent_category_id=parent_category_id
        )
        
        if not category.validate():
            errors = category.get_validation_errors()
            raise ValueError(f"Validation failed: {', '.join(errors)}")
        
        if self._category_repository.save(category):
            return category
        
        raise RuntimeError("Failed to save category")
    
    def get_category(self, category_id: str) -> Optional[Category]:
        """Get category by ID"""
        category = self._category_repository.find_by_id(category_id)
        return category if isinstance(category, Category) else None
    
    def get_all_categories(self, active_only: bool = False) -> List[Category]:
        """Get all categories"""
        categories = self._category_repository.find_all()
        result = [c for c in categories if isinstance(c, Category)]
        
        if active_only:
            result = [c for c in result if c.is_active]
        
        return result
    
    def get_child_categories(self, parent_category_id: str) -> List[Category]:
        """Get child categories of a parent"""
        categories = self.get_all_categories(active_only=True)
        return [
            c for c in categories
            if c.parent_category_id == parent_category_id
        ]
    
    def update_category(
        self,
        category_id: str,
        **kwargs
    ) -> Optional[Category]:
        """Update category"""
        category = self.get_category(category_id)
        if not category:
            return None
        
        # Update allowed fields
        if 'name' in kwargs:
            category.name = kwargs['name']
        if 'description' in kwargs:
            category.description = kwargs['description']
        if 'parent_category_id' in kwargs:
            parent_id = kwargs['parent_category_id']
            if parent_id:
                parent = self.get_category(parent_id)
                if not parent:
                    raise ValueError("Parent category not found")
            category.parent_category_id = parent_id
        if 'is_active' in kwargs:
            category.is_active = kwargs['is_active']
        
        if not category.validate():
            errors = category.get_validation_errors()
            raise ValueError(f"Validation failed: {', '.join(errors)}")
        
        if self._category_repository.save(category):
            return category
        
        return None
    
    def delete_category(self, category_id: str) -> bool:
        """Delete category (soft delete)"""
        category = self.get_category(category_id)
        if not category:
            return False
        
        # Check if category has children
        children = self.get_child_categories(category_id)
        if children:
            raise ValueError("Cannot delete category with child categories")
        
        category.is_active = False
        return self._category_repository.save(category)

