from datetime import date

from pydantic import BaseModel


class RentCarRequest(BaseModel):
    """
    Pydantic model for the request body of the car rental endpoint.
    This acts as a Data Transfer Object (DTO).
    """

    customer_id: int
    car_id: int
    start_date: date
    end_date: date
