from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from car_rental.domain.models import Car, Customer, Rental


class TestCarModel:
    def test_create_car_with_valid_license_plate(self):
        car = Car(
            license_plate="PBA-1234",
            make="Toyota",
            model="Hilux",
            year=2022,
        )
        assert car.license_plate == "PBA-1234"

    def test_create_car_with_invalid_license_plate_raises_error(self):
        with pytest.raises(ValidationError) as exc_info:
            Car(
                license_plate="PBA1234",  # Missing hyphen
                make="Toyota",
                model="Hilux",
                year=2022,
            )
        assert "Invalid license plate format" in str(exc_info.value)

    def test_create_car_with_invalid_year_raises_error(self):
        with pytest.raises(ValidationError):
            Car(
                license_plate="PBA-1234",
                make="Toyota",
                model="Hilux",
                year=1989,  # Year is too old
            )


class TestRentalModel:
    def test_create_rental_with_valid_dates(self):
        start = date.today()
        end = start + timedelta(days=5)
        rental = Rental(
            car_id=1,
            customer_id=1,
            start_date=start,
            end_date=end,
        )
        assert rental.end_date > rental.start_date

    def test_create_rental_with_invalid_dates_raises_error(self):
        start = date.today()
        end = start - timedelta(days=1)  # End date is before start date
        with pytest.raises(ValidationError) as exc_info:
            Rental(
                car_id=1,
                customer_id=1,
                start_date=start,
                end_date=end,
            )
        assert "End date must be after start date" in str(exc_info.value)


class TestCustomerModel:
    def test_create_customer_with_valid_email(self):
        customer = Customer(
            name="John Doe", email="john.doe@example.com", phone_number="0991234567"
        )
        assert customer.email == "john.doe@example.com"

    def test_create_customer_with_invalid_email_raises_error(self):
        with pytest.raises(ValidationError) as exc_info:
            Customer(
                name="Jane Doe",
                email="jane.doe@",  # Invalid email
                phone_number="0987654321",
            )
        assert "valid email address" in str(exc_info.value)
