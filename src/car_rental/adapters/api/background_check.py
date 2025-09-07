import aiohttp

from car_rental.adapters.exceptions import ApiCommunicationError
from car_rental.application.ports.external_services import BackgroundCheckPort
from car_rental.domain.types import BackgroundCheckResult, Customer


class HttpBackgroundCheckAdapter(BackgroundCheckPort):
    def __init__(self, base_url: str, api_key: str):
        self._base_url = base_url
        self._api_key = api_key

    async def perform_check(self, customer: Customer) -> BackgroundCheckResult:
        """
        Makes an HTTP POST request to the external background check API.
        """
        url = f"{self._base_url}/v1/checks"
        headers = {"Authorization": f"Bearer {self._api_key}"}
        payload = {"name": customer.name, "email": customer.email}

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(url, json=payload, headers=headers) as response:
                    response.raise_for_status()
                    data = await response.json()
                    return BackgroundCheckResult(
                        customer_id=customer.id,
                        status=data["status"],
                        report_details=data["details"],
                    )
            except aiohttp.ClientError as e:
                raise ApiCommunicationError(
                    f"Background check API \
                                            request failed: {e}"
                ) from e
