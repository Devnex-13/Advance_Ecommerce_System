"""
Authentication and authorization service
"""
import bcrypt
from typing import Optional
from ..models.user import User, UserRole
from ..core.base import BaseRepository


class AuthenticationService:
    """Service for user authentication"""
    
    def __init__(self, user_repository: BaseRepository):
        self._user_repository = user_repository
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """Verify password against hash"""
        try:
            return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
        except Exception:
            return False
    
    def register(
        self,
        username: str,
        email: str,
        password: str,
        role: UserRole = UserRole.CUSTOMER,
        **kwargs
    ) -> Optional[User]:
        """Register a new user"""
        # Check if username or email already exists
        # Use repository's find methods if available
        if hasattr(self._user_repository, 'find_by_username'):
            if self._user_repository.find_by_username(username):
                raise ValueError("Username already exists")
        else:
            existing_users = self._user_repository.find_all()
            for user in existing_users:
                if isinstance(user, User) and user.username == username:
                    raise ValueError("Username already exists")
        
        if hasattr(self._user_repository, 'find_by_email'):
            if self._user_repository.find_by_email(email):
                raise ValueError("Email already exists")
        else:
            existing_users = self._user_repository.find_all()
            for user in existing_users:
                if isinstance(user, User) and user.email == email:
                    raise ValueError("Email already exists")
        
        # Create new user
        password_hash = self.hash_password(password)
        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            role=role,
            **kwargs
        )
        
        if not user.validate():
            errors = user.get_validation_errors()
            raise ValueError(f"Validation failed: {', '.join(errors)}")
        
        if self._user_repository.save(user):
            return user
        return None
    
    def login(self, username: str, password: str) -> Optional[User]:
        """Authenticate user and return user object"""
        users = self._user_repository.find_all()
        for user in users:
            if isinstance(user, User):
                if user.username == username and user.is_active:
                    if self.verify_password(password, user.password_hash):
                        user.update_last_login()
                        self._user_repository.save(user)
                        return user
        return None
    
    def change_password(self, user: User, old_password: str, new_password: str) -> bool:
        """Change user password"""
        if not self.verify_password(old_password, user.password_hash):
            return False
        
        if len(new_password) < 6:
            raise ValueError("Password must be at least 6 characters")
        
        user.password_hash = self.hash_password(new_password)
        return self._user_repository.save(user)


class AuthorizationService:
    """Service for authorization checks"""
    
    @staticmethod
    def can_manage_products(user: User) -> bool:
        """Check if user can manage products"""
        return user.can_manage_products()
    
    @staticmethod
    def can_view_orders(user: User) -> bool:
        """Check if user can view orders"""
        return user.role in [UserRole.ADMIN, UserRole.MANAGER, UserRole.CUSTOMER]
    
    @staticmethod
    def can_manage_users(user: User) -> bool:
        """Check if user can manage other users"""
        return user.role == UserRole.ADMIN
    
    @staticmethod
    def can_access_admin_panel(user: User) -> bool:
        """Check if user can access admin panel"""
        return user.role in [UserRole.ADMIN, UserRole.MANAGER]

