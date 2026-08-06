from abc import ABC, abstractmethod
from typing import AsyncGenerator, Dict, Any

class Connector(ABC):
    """
    Abstract Base Class for all ContextAI Connectors.
    Third-party developers must implement this to create a valid plugin.
    Connectors should contain NO business logic, only data extraction and normalization.
    """
    
    @abstractmethod
    async def connect(self, auth_credentials: Dict[str, str]) -> bool:
        """Authenticate with the external service."""
        pass

    @abstractmethod
    async def sync(self, since_timestamp: float) -> AsyncGenerator[Dict[str, Any], None]:
        """Yield normalized KnowledgeObject payloads for historical sync."""
        pass

    @abstractmethod
    async def watch(self) -> AsyncGenerator[Dict[str, Any], None]:
        """Yield normalized KnowledgeObject payloads in real-time."""
        pass

    @abstractmethod
    def normalize(self, raw_payload: Any) -> Dict[str, Any]:
        """Convert a raw third-party payload into a standardized KnowledgeObject dict."""
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        """Clean up connections."""
        pass
