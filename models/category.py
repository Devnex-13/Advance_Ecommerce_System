"""
Category model for product categorization
"""
from typing import Optional, List
from ..core.base import BaseEntity


class Category(BaseEntity):
    """Product category entity"""
    
    def __init__(
        self,
        name: str,
        description: Optional[str] = None,
        parent_category_id: Optional[str] = None,
        category_id: Optional[str] = None
    ):
        super().__init__(category_id)
        self._name = name
        self._description = description
        self._parent_category_id = parent_category_id
        self._is_active = True
    
    @property
    def name(self) -> str:
        return self._name
    
    @name.setter
    def name(self, value: str) -> None:
        self._name = value
        self.touch()
    
    @property
    def description(self) -> Optional[str]:
        return self._description
    
    @description.setter
    def description(self, value: Optional[str]) -> None:
        self._description = value
        self.touch()
    
    @property
    def parent_category_id(self) -> Optional[str]:
        return self._parent_category_id
    
    @parent_category_id.setter
    def parent_category_id(self, value: Optional[str]) -> None:
        self._parent_category_id = value
        self.touch()
    
    @property
    def is_active(self) -> bool:
        return self._is_active
    
    @is_active.setter
    def is_active(self, value: bool) -> None:
        self._is_active = value
        self.touch()
    
    def get_validation_errors(self) -> list:
        """Validate category data"""
        errors = []
        
        if not self._name or len(self._name.strip()) < 2:
            errors.append("Category name must be at least 2 characters")
        
        return errors
    
    def __repr__(self) -> str:
        return f"Category(id={self.id}, name={self._name})"

