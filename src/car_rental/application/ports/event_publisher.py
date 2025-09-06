from abc import ABC, abstractmethod
from typing import Any, Dict


class EventPublisherPort(ABC):
    """
    Defines the interface for an event publisher.
    This is a driven port for sending messages to a message broker.
    """

    @abstractmethod
    async def publish(self, event_name: str, data: Dict[str, Any]) -> None:
        """Publishes an event to the message broker."""
        raise NotImplementedError
