from abc import ABC, abstractmethod
from typing import List, Dict
from schemas import DatasetHit

class BaseBioAdapter(ABC):
    name: str
    category: str

    @abstractmethod
    def search(self, query: str, limit: int = 5, **kwargs) -> List[DatasetHit]:
        """Query repository API and return standardized DatasetHit items."""
        pass

ADAPTER_REGISTRY: Dict[str, BaseBioAdapter] = {}

def register_adapter(cls):
    instance = cls()
    ADAPTER_REGISTRY[instance.name] = instance
    return cls