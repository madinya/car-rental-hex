from abc import ABC, abstractmethod

from car_rental.domain.types import BackgroundCheckResult, Customer


class BackgroundCheckPort(ABC):
    """
    Defines the interface for a third-party background check service.
    This is a driven port.
    """

    @abstractmethod
    async def perform_check(self, customer: Customer) -> BackgroundCheckResult:
        """Performs a background check for a given customer."""
        raise NotImplementedError
