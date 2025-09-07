import pytest
from aiohttp import web

from car_rental.adapters.api.background_check import HttpBackgroundCheckAdapter
from car_rental.adapters.exceptions import ApiCommunicationError
from car_rental.domain.types import Customer

# This test uses pytest-aiohttp to create a mock server.


@pytest.fixture
def customer():
    return Customer(
        id=1, name="John Doe", email="john.doe@example.com", phone_number="123"
    )


async def handle_success(request):
    """A mock server handler for successful responses."""
    assert request.headers["Authorization"] == "Bearer test-key"
    return web.json_response(
        {"status": "approved", "details": "No issues found."}, status=200
    )


async def handle_server_error(request):
    """A mock server handler for 500 errors."""
    return web.Response(text="Internal Server Error", status=500)


@pytest.mark.asyncio
async def test_perform_check_success(aiohttp_server, customer):
    # Arrange
    app = web.Application()
    app.router.add_post("/v1/checks", handle_success)
    server = await aiohttp_server(app)

    adapter = HttpBackgroundCheckAdapter(
        base_url=f"http://{server.host}:{server.port}", api_key="test-key"
    )

    # Act
    result = await adapter.perform_check(customer)

    # Assert
    assert result.status == "approved"
    assert result.report_details == "No issues found."
    assert result.customer_id == customer.id


@pytest.mark.asyncio
async def test_perform_check_handles_api_error(aiohttp_server, customer):
    # Arrange
    app = web.Application()
    app.router.add_post("/v1/checks", handle_server_error)
    server = await aiohttp_server(app)

    adapter = HttpBackgroundCheckAdapter(
        base_url=f"http://{server.host}:{server.port}", api_key="test-key"
    )

    # Act & Assert
    with pytest.raises(ApiCommunicationError) as exc_info:
        await adapter.perform_check(customer)

    assert "Background check API request failed" in str(exc_info.value)
