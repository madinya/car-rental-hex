from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, status

from car_rental.application.use_cases.rent_car import RentCarUseCase
from car_rental.domain.types import Rental
from car_rental.infrastructure.api.dtos import RentCarRequest
from car_rental.infrastructure.container import AppContainer

# Create an API router
router = APIRouter()


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=Rental,
)
@inject
async def rent_a_car(
    request: RentCarRequest,
    use_case: RentCarUseCase = Depends(Provide[AppContainer.rent_car_use_case]),
) -> Rental:
    """
    API endpoint to rent a car.
    It depends on the RentCarUseCase, which is injected by the container.
    """
    created_rental = await use_case.execute(
        customer_id=request.customer_id,
        car_id=request.car_id,
        start_date=request.start_date,
        end_date=request.end_date,
    )
    return created_rental
