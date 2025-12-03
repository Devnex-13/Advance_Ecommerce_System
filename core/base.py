"""
Base classes for entities and services
"""
from abc import ABC
from typing import Optional, List, Dict
from datetime import datetime
import uuid
from .interfaces import Identifiable, Timestampable, Validatable, Observable, Observer


class BaseEntity(Identifiable, Timestampable, Validatable):
    """Base class for all entities"""
    
    def __init__(self, entity_id: Optional[str] = None):
        self._id = entity_id or str(uuid.uuid4())
        self._created_at = datetime.now()
        self._updated_at = datetime.now()
    
    @property
    def id(self) -> str:
        return self._id
    
    @property
    def created_at(self) -> datetime:
        return self._created_at
    
    @property
    def updated_at(self) -> datetime:
        return self._updated_at
    
    def touch(self) -> None:
        """Update the updated_at timestamp"""
        self._updated_at = datetime.now()
    
    def validate(self) -> bool:
        """Default validation - can be overridden"""
        return len(self.get_validation_errors()) == 0
    
    def get_validation_errors(self) -> list:
        """Default validation errors - should be overridden"""
        return []
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, BaseEntity):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        return hash(self.id)
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.id})"


class BaseObservable(Observable):
    """Base implementation of Observable pattern"""
    
    def __init__(self):
        self._observers: List[Observer] = []
    
    def attach(self, observer: Observer) -> None:
        if observer not in self._observers:
            self._observers.append(observer)
    
    def detach(self, observer: Observer) -> None:
        if observer in self._observers:
            self._observers.remove(observer)
    
    def notify(self, event: str, data: dict) -> None:
        for observer in self._observers:
            observer.update(self, event, data)


class BaseRepository(ABC):
    """Base repository implementation"""
    
    def __init__(self):
        self._storage: Dict[str, Identifiable] = {}
    
    def save(self, entity: Identifiable) -> bool:
        """Save entity to storage"""
        try:
            self._storage[entity.id] = entity
            return True
        except Exception:
            return False
    
    def find_by_id(self, entity_id: str) -> Optional[Identifiable]:
        """Find entity by ID"""
        return self._storage.get(entity_id)
    
    def find_all(self) -> List[Identifiable]:
        """Find all entities"""
        return list(self._storage.values())
    
    def delete(self, entity_id: str) -> bool:
        """Delete entity by ID"""
        if entity_id in self._storage:
            del self._storage[entity_id]
            return True
        return False
    
    def exists(self, entity_id: str) -> bool:
        """Check if entity exists"""
        return entity_id in self._storage
    
    def count(self) -> int:
        """Get total count of entities"""
        return len(self._storage)
    
    def clear(self) -> None:
        """Clear all entities"""
        self._storage.clear()

