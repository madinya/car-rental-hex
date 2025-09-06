from __future__ import annotations

from abc import ABC, abstractmethod
from types import TracebackType
from typing import Type

from .repositories import (
    CarRepositoryPort,
    CustomerRepositoryPort,
    MaintenanceRepositoryPort,
    RentalRepositoryPort,
)


class UnitOfWorkPort(ABC):
    """
    Defines the interface for the Unit of Work pattern.
    Provides an atomic context for repository operations.
    """

    async def __aenter__(self) -> UnitOfWorkPort:
        return self

    async def __aexit__(
        self,
        exc_type: Type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if exc_type:
            await self.rollback()
        else:
            await self.commit()

    @abstractmethod
    async def commit(self) -> None:
        raise NotImplementedError

    @abstractmethod
    async def rollback(self) -> None:
        raise NotImplementedError


class IRentalUnitOfWork(UnitOfWorkPort):
    """Unit of Work interface for rental-related operations."""

    cars: CarRepositoryPort
    customers: CustomerRepositoryPort
    rentals: RentalRepositoryPort


class IMaintenanceUnitOfWork(UnitOfWorkPort):
    """Unit of Work interface for maintenance-related operations."""

    cars: CarRepositoryPort
    maintenance_records: MaintenanceRepositoryPort
