from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from car_rental.application.ports.repositories import (
    CarRepositoryPort,
    CustomerRepositoryPort,
    RentalRepositoryPort,
)
from car_rental.application.ports.unit_of_work import IRentalUnitOfWork
from car_rental.domain.types import Car, Customer, Rental


class SqlAlchemyCarRepository(CarRepositoryPort):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, car_id: int) -> Optional[Car]:
        return await self._session.get(Car, car_id)

    async def add(self, car: Car) -> Car:
        self._session.add(car)
        await self._session.flush()
        return car

    async def update(self, car: Car) -> Car:
        self._session.add(car)
        await self._session.flush()
        return car

    async def list_all(self) -> List[Car]:
        result = await self._session.execute(select(Car))
        return list(result.scalars().all())


class SqlAlchemyCustomerRepository(CustomerRepositoryPort):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, customer_id: int) -> Optional[Customer]:
        return await self._session.get(Customer, customer_id)

    async def add(self, customer: Customer) -> Customer:
        self._session.add(customer)
        await self._session.flush()
        return customer


class SqlAlchemyRentalRepository(RentalRepositoryPort):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, rental_id: int) -> Optional[Rental]:
        return await self._session.get(Rental, rental_id)

    async def add(self, rental: Rental) -> Rental:
        self._session.add(rental)
        await self._session.flush()
        return rental


class SqlAlchemyUnitOfWork(IRentalUnitOfWork):
    def __init__(self, session_factory):
        self._session_factory = session_factory

    async def __aenter__(self):
        self.session = self._session_factory()
        self.cars = SqlAlchemyCarRepository(self.session)
        self.customers = SqlAlchemyCustomerRepository(self.session)
        self.rentals = SqlAlchemyRentalRepository(self.session)
        return await super().__aenter__()

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()
