from datetime import date, timedelta
from typing import Dict, List, Optional

import pytest

from car_rental.application.ports.repositories import (
    CarRepositoryPort,
    CustomerRepositoryPort,
    RentalRepositoryPort,
)
from car_rental.application.ports.unit_of_work import IRentalUnitOfWork
from car_rental.application.use_cases.rent_car import RentCarUseCase
from car_rental.domain.exceptions import (
    CarAlreadyRentedException,
    CarNotFoundException,
    CustomerNotFoundException,
)
from car_rental.domain.types import Car, CarStatus, Customer, Rental

# --- Fakes for Testing ---
# These are in-memory implementations of our ports to test the use case in isolation.


class FakeCarRepository(CarRepositoryPort):
    def __init__(self, cars: List[Car]):
        # The fix is here: only add cars that have a non-None ID.
        self._cars: Dict[int, Car] = {car.id: car for car in cars if car.id is not None}

    async def get_by_id(self, car_id: int) -> Optional[Car]:
        return self._cars.get(car_id)

    async def update(self, car: Car) -> Car:
        if car.id is None:
            raise ValueError("Cannot update a car without an ID")
        self._cars[car.id] = car
        return car

    async def add(self, car: Car) -> Car:
        raise NotImplementedError

    async def list_all(self) -> List[Car]:
        raise NotImplementedError


class FakeCustomerRepository(CustomerRepositoryPort):
    def __init__(self, customers: List[Customer]):
        # The fix is here: only add customers that have a non-None ID.
        self._customers: Dict[int, Customer] = {
            c.id: c for c in customers if c.id is not None
        }

    async def get_by_id(self, customer_id: int) -> Optional[Customer]:
        return self._customers.get(customer_id)

    async def add(self, customer: Customer) -> Customer:
        raise NotImplementedError


class FakeRentalRepository(RentalRepositoryPort):
    def __init__(self):
        self._rentals: Dict[int, Rental] = {}
        self._next_id = 1

    async def add(self, rental: Rental) -> Rental:
        rental.id = self._next_id
        self._rentals[self._next_id] = rental
        self._next_id += 1
        return rental

    async def get_by_id(self, rental_id: int) -> Optional[Rental]:
        raise NotImplementedError


class FakeRentalUnitOfWork(IRentalUnitOfWork):
    def __init__(self, cars: List[Car], customers: List[Customer]):
        self.cars = FakeCarRepository(cars)
        self.customers = FakeCustomerRepository(customers)
        self.rentals = FakeRentalRepository()
        self.committed = False

    async def commit(self) -> None:
        self.committed = True

    async def rollback(self) -> None:
        pass


@pytest.mark.asyncio
class TestRentCarUseCase:
    def setup_method(self):
        self.available_car = Car(
            id=1,
            license_plate="PBA-1234",
            make="Toyota",
            model="Hilux",
            year=2022,
            status=CarStatus.AVAILABLE,
        )
        self.rented_car = Car(
            id=2,
            license_plate="GSB-5678",
            make="Kia",
            model="Sportage",
            year=2021,
            status=CarStatus.RENTED,
        )
        self.customer = Customer(
            id=1,
            name="John Doe",
            email="john.doe@example.com",
            phone_number="0991234567",
        )

        self.uow = FakeRentalUnitOfWork(
            cars=[self.available_car, self.rented_car], customers=[self.customer]
        )
        self.use_case = RentCarUseCase(self.uow)

    async def test_rent_car_happy_path(self):
        start_date = date.today()
        end_date = start_date + timedelta(days=5)

        created_rental = await self.use_case.execute(
            customer_id=1,
            car_id=1,
            start_date=start_date,
            end_date=end_date,
        )

        assert self.uow.committed is True
        assert created_rental is not None
        assert created_rental.car_id == 1
        assert created_rental.customer_id == 1
        updated_car = await self.uow.cars.get_by_id(1)
        assert updated_car.status == CarStatus.RENTED

    async def test_rent_car_fails_if_customer_not_found(self):
        with pytest.raises(CustomerNotFoundException):
            await self.use_case.execute(
                customer_id=999,
                car_id=1,
                start_date=date.today(),
                end_date=date.today() + timedelta(days=5),
            )
        assert self.uow.committed is False

    async def test_rent_car_fails_if_car_not_found(self):
        with pytest.raises(CarNotFoundException):
            await self.use_case.execute(
                customer_id=1,
                car_id=999,
                start_date=date.today(),
                end_date=date.today() + timedelta(days=5),
            )
        assert self.uow.committed is False

    async def test_rent_car_fails_if_car_is_not_available(self):
        with pytest.raises(CarAlreadyRentedException):
            await self.use_case.execute(
                customer_id=1,
                car_id=2,
                start_date=date.today(),
                end_date=date.today() + timedelta(days=5),
            )
        assert self.uow.committed is False
