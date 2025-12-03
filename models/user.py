"""
User model with role-based access control
"""
from typing import Optional
from enum import Enum
from datetime import datetime
from ..core.base import BaseEntity


class UserRole(Enum):
    """User role enumeration"""
    CUSTOMER = "customer"
    ADMIN = "admin"
    MANAGER = "manager"


class User(BaseEntity):
    """User entity with authentication and authorization"""
    
    def __init__(
        self,
        username: str,
        email: str,
        password_hash: str,
        role: UserRole = UserRole.CUSTOMER,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        phone: Optional[str] = None,
        address: Optional[str] = None,
        user_id: Optional[str] = None
    ):
        super().__init__(user_id)
        self._username = username
        self._email = email
        self._password_hash = password_hash
        self._role = role
        self._first_name = first_name
        self._last_name = last_name
        self._phone = phone
        self._address = address
        self._is_active = True
        self._last_login: Optional[datetime] = None
    
    @property
    def username(self) -> str:
        return self._username
    
    @property
    def email(self) -> str:
        return self._email
    
    @property
    def password_hash(self) -> str:
        return self._password_hash
    
    @password_hash.setter
    def password_hash(self, value: str) -> None:
        self._password_hash = value
        self.touch()
    
    @property
    def role(self) -> UserRole:
        return self._role
    
    @role.setter
    def role(self, value: UserRole) -> None:
        self._role = value
        self.touch()
    
    @property
    def first_name(self) -> Optional[str]:
        return self._first_name
    
    @first_name.setter
    def first_name(self, value: Optional[str]) -> None:
        self._first_name = value
        self.touch()
    
    @property
    def last_name(self) -> Optional[str]:
        return self._last_name
    
    @last_name.setter
    def last_name(self, value: Optional[str]) -> None:
        self._last_name = value
        self.touch()
    
    @property
    def full_name(self) -> str:
        """Get full name or username if name not available"""
        if self._first_name and self._last_name:
            return f"{self._first_name} {self._last_name}"
        return self._username
    
    @property
    def phone(self) -> Optional[str]:
        return self._phone
    
    @phone.setter
    def phone(self, value: Optional[str]) -> None:
        self._phone = value
        self.touch()
    
    @property
    def address(self) -> Optional[str]:
        return self._address
    
    @address.setter
    def address(self, value: Optional[str]) -> None:
        self._address = value
        self.touch()
    
    @property
    def is_active(self) -> bool:
        return self._is_active
    
    @is_active.setter
    def is_active(self, value: bool) -> None:
        self._is_active = value
        self.touch()
    
    @property
    def last_login(self) -> Optional[datetime]:
        return self._last_login
    
    def update_last_login(self) -> None:
        """Update last login timestamp"""
        self._last_login = datetime.now()
        self.touch()
    
    def is_admin(self) -> bool:
        """Check if user is admin"""
        return self._role == UserRole.ADMIN
    
    def is_manager(self) -> bool:
        """Check if user is manager"""
        return self._role == UserRole.MANAGER
    
    def can_manage_products(self) -> bool:
        """Check if user can manage products"""
        return self._role in [UserRole.ADMIN, UserRole.MANAGER]
    
    def get_validation_errors(self) -> list:
        """Validate user data"""
        errors = []
        
        if not self._username or len(self._username.strip()) < 3:
            errors.append("Username must be at least 3 characters")
        
        if not self._email or "@" not in self._email:
            errors.append("Invalid email address")
        
        if not self._password_hash:
            errors.append("Password hash is required")
        
        return errors
    
    def __repr__(self) -> str:
        return f"User(id={self.id}, username={self._username}, role={self._role.value})"

