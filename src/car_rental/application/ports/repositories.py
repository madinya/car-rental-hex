from abc import ABC, abstractmethod
from typing import List, Optional

# Import the concrete Pydantic models from our new central types module.
# This removes the need for placeholder classes and resolves the type mismatch.
from car_rental.domain.types import Car, Customer, Maintenance, Rental


class CarRepositoryPort(ABC):
    @abstractmethod
    async def get_by_id(self, car_id: int) -> Optional[Car]:
        raise NotImplementedError

    @abstractmethod
    async def list_all(self) -> List[Car]:
        raise NotImplementedError

    @abstractmethod
    async def add(self, car: Car) -> Car:
        raise NotImplementedError

    @abstractmethod
    async def update(self, car: Car) -> Car:
        raise NotImplementedError


class CustomerRepositoryPort(ABC):
    @abstractmethod
    async def get_by_id(self, customer_id: int) -> Optional[Customer]:
        raise NotImplementedError

    @abstractmethod
    async def add(self, customer: Customer) -> Customer:
        raise NotImplementedError


class RentalRepositoryPort(ABC):
    @abstractmethod
    async def get_by_id(self, rental_id: int) -> Optional[Rental]:
        raise NotImplementedError

    @abstractmethod
    async def add(self, rental: Rental) -> Rental:
        raise NotImplementedError


class MaintenanceRepositoryPort(ABC):
    @abstractmethod
    async def add(self, maintenance: Maintenance) -> Maintenance:
        raise NotImplementedError
