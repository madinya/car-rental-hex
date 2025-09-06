from datetime import date, timedelta
from typing import Generator, cast

import pytest
import pytest_asyncio
from httpx import AsyncClient

from car_rental.adapters.memory.repositories import InMemoryUnitOfWork
from car_rental.domain.types import Car, CarStatus, Customer
from car_rental.infrastructure.api.main import app, container

# --- Corrected Test Fixtures ---


@pytest.fixture(scope="function")
def test_app() -> Generator:
    """
    Fixture to configure the app for testing. It overrides the container's
    configuration to use the in-memory adapters and wires the necessary modules.
    """
    container.wire(modules=["car_rental.infrastructure.api.routers.rentals"])
    with container.config.app_env.override("test"):
        yield app
    container.unwire()


@pytest_asyncio.fixture(scope="function")
async def client(test_app):
    """
    Fixture to create an async test client for the configured test_app.
    """
    async with AsyncClient(app=test_app, base_url="http://test") as client:
        yield client


@pytest.fixture(scope="function")
def uow() -> Generator[InMemoryUnitOfWork, None, None]:
    uow_instance = container.rental_uow()
    container.rental_uow.override(uow_instance)
    # Use cast to inform mypy of the concrete type
    yield cast(InMemoryUnitOfWork, uow_instance)
    container.rental_uow.reset_override()


@pytest.mark.asyncio
class TestRentalsApi:
    async def test_rent_car_happy_path(
        self, client: AsyncClient, uow: InMemoryUnitOfWork
    ):
        # Arrange: Seed the in-memory database with initial data
        test_customer = await uow.customers.add(
            Customer(name="John Test", email="test@example.com", phone_number="12345")
        )
        test_car = await uow.cars.add(
            Car(
                license_plate="TST-0001",
                make="Test",
                model="Model",
                year=2024,
                status=CarStatus.AVAILABLE,
            )
        )

        request_data = {
            "customer_id": test_customer.id,
            "car_id": test_car.id,
            "start_date": date.today().isoformat(),
            "end_date": (date.today() + timedelta(days=5)).isoformat(),
        }

        # Act
        response = await client.post("/v1/rentals", json=request_data)

        # Assert
        assert response.status_code == 201
        response_json = response.json()
        assert response_json["car_id"] == test_car.id

        updated_car = await uow.cars.get_by_id(test_car.id)
        assert updated_car is not None
        assert updated_car.status == CarStatus.RENTED

    async def test_rent_car_fails_if_car_not_found(
        self, client: AsyncClient, uow: InMemoryUnitOfWork
    ):
        # Arrange: Seed the database with the customer that IS expected to exist.
        test_customer = await uow.customers.add(
            Customer(name="Jane Test", email="jane@example.com", phone_number="54321")
        )

        request_data = {
            "customer_id": test_customer.id,
            "car_id": 999,  # This car does not exist
            "start_date": date.today().isoformat(),
            "end_date": (date.today() + timedelta(days=5)).isoformat(),
        }

        # Act
        response = await client.post("/v1/rentals", json=request_data)

        # Assert
        assert response.status_code == 404
        assert "Car with ID '999' was not found" in response.text
