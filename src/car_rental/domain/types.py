import re
from datetime import date
from enum import Enum

from pydantic import BaseModel, EmailStr, Field, field_validator


class CarStatus(str, Enum):
    """Enumeration for the possible statuses of a car."""

    AVAILABLE = "available"
    RENTED = "rented"
    MAINTENANCE = "maintenance"


class RentalStatus(str, Enum):
    """Enumeration for the possible statuses of a rental."""

    PENDING = "pending"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Customer(BaseModel):
    """Represents a customer in the system."""

    id: int | None = None
    name: str
    email: EmailStr
    phone_number: str


class Car(BaseModel):
    """Represents a car available for rental."""

    id: int | None = None
    license_plate: str = Field(..., max_length=8)
    make: str
    model: str
    year: int = Field(..., gt=1990)
    status: CarStatus = CarStatus.AVAILABLE

    @field_validator("license_plate")
    @classmethod
    def validate_license_plate(cls, value: str) -> str:
        """
        Validates the license plate format for Ecuador (e.g., PBA-1234).
        """
        ecuadorian_plate_regex = r"^[A-Z]{3}-\d{4}$"
        if not re.match(ecuadorian_plate_regex, value):
            raise ValueError("Invalid license plate format. Expected format: ABC-1234")
        return value


class Rental(BaseModel):
    """Represents a rental agreement."""

    id: int | None = None
    car_id: int
    customer_id: int
    start_date: date
    end_date: date
    status: RentalStatus = RentalStatus.PENDING

    @field_validator("end_date")
    @classmethod
    def validate_end_date(cls, value: date, values) -> date:
        """
        Validates that the end date is after the start date.
        """
        if "start_date" in values.data and value <= values.data["start_date"]:
            raise ValueError("End date must be after start date")
        return value


class Maintenance(BaseModel):
    """Represents a maintenance record for a car."""

    id: int | None = None
    car_id: int
    date: date
    details: str


class BackgroundCheckResult(BaseModel):
    customer_id: int
    status: str  # e.g., "approved", "rejected"
    report_details: str
