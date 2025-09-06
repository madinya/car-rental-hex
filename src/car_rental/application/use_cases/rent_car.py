from datetime import date

from car_rental.application.ports.unit_of_work import IRentalUnitOfWork
from car_rental.domain.exceptions import (
    CarAlreadyRentedException,
    CarNotFoundException,
    CustomerNotFoundException,
)
from car_rental.domain.types import CarStatus, Rental


class RentCarUseCase:
    """
    This use case handles the logic for renting a car to a customer.
    """

    def __init__(self, uow: IRentalUnitOfWork):
        self._uow = uow

    async def execute(
        self,
        customer_id: int,
        car_id: int,
        start_date: date,
        end_date: date,
    ) -> Rental:
        """
        Executes the car rental process.

        :param customer_id: The ID of the customer renting the car.
        :param car_id: The ID of the car being rented.
        :param start_date: The start date of the rental.
        :param end_date: The end date of the rental.
        :return: The newly created Rental object.
        :raises CustomerNotFoundException: if the customer does not exist.
        :raises CarNotFoundException: if the car does not exist.
        :raises CarAlreadyRentedException: if the car is not available.
        """
        async with self._uow:
            # 1. Fetch customer and car from the repository
            customer = await self._uow.customers.get_by_id(customer_id)
            if not customer:
                raise CustomerNotFoundException(customer_id)

            car = await self._uow.cars.get_by_id(car_id)
            if not car:
                raise CarNotFoundException(car_id)

            # 2. Check business rules
            if car.status != CarStatus.AVAILABLE:
                raise CarAlreadyRentedException(car_id)

            # 3. Update car status
            car.status = CarStatus.RENTED
            await self._uow.cars.update(car)

            # 4. Create new rental
            new_rental = Rental(
                car_id=car_id,
                customer_id=customer_id,
                start_date=start_date,
                end_date=end_date,
            )
            created_rental = await self._uow.rentals.add(new_rental)

            # 5. Commit the unit of work
            await self._uow.commit()

            return created_rental
