"""
Interface definitions using ABC (Abstract Base Classes)
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime


class Identifiable(ABC):
    """Interface for entities that have unique identifiers"""
    
    @property
    @abstractmethod
    def id(self) -> str:
        """Return unique identifier"""
        pass


class Timestampable(ABC):
    """Interface for entities with timestamps"""
    
    @property
    @abstractmethod
    def created_at(self) -> datetime:
        """Return creation timestamp"""
        pass
    
    @property
    @abstractmethod
    def updated_at(self) -> datetime:
        """Return last update timestamp"""
        pass


class Validatable(ABC):
    """Interface for entities that can validate themselves"""
    
    @abstractmethod
    def validate(self) -> bool:
        """Validate the entity and return True if valid"""
        pass
    
    @abstractmethod
    def get_validation_errors(self) -> List[str]:
        """Return list of validation errors"""
        pass


class Repository(ABC):
    """Generic repository interface for data persistence"""
    
    @abstractmethod
    def save(self, entity: Identifiable) -> bool:
        """Save an entity"""
        pass
    
    @abstractmethod
    def find_by_id(self, entity_id: str) -> Optional[Identifiable]:
        """Find entity by ID"""
        pass
    
    @abstractmethod
    def find_all(self) -> List[Identifiable]:
        """Find all entities"""
        pass
    
    @abstractmethod
    def delete(self, entity_id: str) -> bool:
        """Delete entity by ID"""
        pass
    
    @abstractmethod
    def exists(self, entity_id: str) -> bool:
        """Check if entity exists"""
        pass


class PaymentStrategy(ABC):
    """Strategy pattern for payment processing"""
    
    @abstractmethod
    def process_payment(self, amount: float, payment_info: Dict[str, Any]) -> bool:
        """Process payment and return True if successful"""
        pass
    
    @abstractmethod
    def get_payment_method_name(self) -> str:
        """Return name of payment method"""
        pass


class Observer(ABC):
    """Observer pattern interface"""
    
    @abstractmethod
    def update(self, subject: Any, event: str, data: Dict[str, Any]) -> None:
        """Receive update notification"""
        pass


class Observable(ABC):
    """Observable pattern interface"""
    
    @abstractmethod
    def attach(self, observer: Observer) -> None:
        """Attach an observer"""
        pass
    
    @abstractmethod
    def detach(self, observer: Observer) -> None:
        """Detach an observer"""
        pass
    
    @abstractmethod
    def notify(self, event: str, data: Dict[str, Any]) -> None:
        """Notify all observers"""
        pass

