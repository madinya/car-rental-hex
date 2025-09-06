# Defines custom exceptions related to business logic violations.


class ApplicationException(Exception):
    """Base class for all application-specific exceptions."""

    @property
    def message(self) -> str:
        return "An application error occurred."


class NotFoundException(ApplicationException):
    """Base exception for when an entity is not found."""


class CarNotFoundException(NotFoundException):
    def __init__(self, car_id: int):
        self.car_id = car_id

    @property
    def message(self) -> str:
        return f"Car with ID '{self.car_id}' was not found."


class CustomerNotFoundException(NotFoundException):
    def __init__(self, customer_id: int):
        self.customer_id = customer_id

    @property
    def message(self) -> str:
        return f"Customer with ID '{self.customer_id}' was not found."


class CarAlreadyRentedException(ApplicationException):
    def __init__(self, car_id: int):
        self.car_id = car_id

    @property
    def message(self) -> str:
        return f"Car with ID '{self.car_id}' is already rented and not available."
