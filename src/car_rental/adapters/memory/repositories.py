from typing import Dict, List, Optional

from car_rental.application.ports.repositories import (
    CarRepositoryPort,
    CustomerRepositoryPort,
    RentalRepositoryPort,
)
from car_rental.application.ports.unit_of_work import IRentalUnitOfWork
from car_rental.domain.types import Car, Customer, Rental


class InMemoryCarRepository(CarRepositoryPort):
    def __init__(self):
        self._cars: Dict[int, Car] = {}

    async def get_by_id(self, car_id: int) -> Optional[Car]:
        return self._cars.get(car_id)

    async def add(self, car: Car) -> Car:
        # In a real DB, the ID would be auto-generated. We simulate that.
        if car.id is None:
            car.id = len(self._cars) + 1
        self._cars[car.id] = car
        return car

    async def update(self, car: Car) -> Car:
        if car.id is None:
            raise ValueError("Car ID cannot be None for an update.")
        self._cars[car.id] = car
        return car

    async def list_all(self) -> List[Car]:
        return list(self._cars.values())


class InMemoryCustomerRepository(CustomerRepositoryPort):
    def __init__(self):
        self._customers: Dict[int, Customer] = {}

    async def get_by_id(self, customer_id: int) -> Optional[Customer]:
        return self._customers.get(customer_id)

    async def add(self, customer: Customer) -> Customer:
        if customer.id is None:
            customer.id = len(self._customers) + 1
        self._customers[customer.id] = customer
        return customer


class InMemoryRentalRepository(RentalRepositoryPort):
    def __init__(self):
        self._rentals: Dict[int, Rental] = {}

    async def get_by_id(self, rental_id: int) -> Optional[Rental]:
        return self._rentals.get(rental_id)

    async def add(self, rental: Rental) -> Rental:
        if rental.id is None:
            rental.id = len(self._rentals) + 1
        self._rentals[rental.id] = rental
        return rental


class InMemoryUnitOfWork(IRentalUnitOfWork):
    def __init__(self):
        self.cars = InMemoryCarRepository()
        self.customers = InMemoryCustomerRepository()
        self.rentals = InMemoryRentalRepository()
        self.committed = False
        self.rolled_back = False

    async def commit(self) -> None:
        self.committed = True

    async def rollback(self) -> None:
        self.rolled_back = True
