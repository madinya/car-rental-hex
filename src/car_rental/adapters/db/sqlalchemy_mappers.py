from sqlalchemy import (
    Column,
    Date,
    ForeignKey,
    Integer,
    String,
    Table,
)
from sqlalchemy import (
    Enum as SQLAlchemyEnum,
)
from sqlalchemy.orm import registry

from car_rental.domain.types import Car, CarStatus, Customer, Rental, RentalStatus

# Create a central registry for all mappings
mapper_registry = registry()

# Define the database tables using SQLAlchemy Core
customers_table = Table(
    "customers",
    mapper_registry.metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name", String(100), nullable=False),
    Column("email", String(100), nullable=False, unique=True),
    Column("phone_number", String(20), nullable=False),
)

cars_table = Table(
    "cars",
    mapper_registry.metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("license_plate", String(8), nullable=False, unique=True),
    Column("make", String(50), nullable=False),
    Column("model", String(50), nullable=False),
    Column("year", Integer, nullable=False),
    Column(
        "status", SQLAlchemyEnum(CarStatus), nullable=False, default=CarStatus.AVAILABLE
    ),
)

rentals_table = Table(
    "rentals",
    mapper_registry.metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("car_id", Integer, ForeignKey("cars.id"), nullable=False),
    Column("customer_id", Integer, ForeignKey("customers.id"), nullable=False),
    Column("start_date", Date, nullable=False),
    Column("end_date", Date, nullable=False),
    Column(
        "status",
        SQLAlchemyEnum(RentalStatus),
        nullable=False,
        default=RentalStatus.PENDING,
    ),
)


def start_mappers():
    """
    Connects our Pydantic domain models to the SQLAlchemy tables.
    This is called "imperative mapping".
    """
    # Clear any existing mappers to ensure a clean state
    mapper_registry.dispose()

    mapper_registry.map_imperatively(Customer, customers_table)
    mapper_registry.map_imperatively(Car, cars_table)
    mapper_registry.map_imperatively(Rental, rentals_table)
