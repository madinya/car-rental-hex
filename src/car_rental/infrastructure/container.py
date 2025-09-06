from dependency_injector import containers, providers

from car_rental.adapters.memory.repositories import InMemoryUnitOfWork
from car_rental.application.ports.unit_of_work import (
    IMaintenanceUnitOfWork,
    IRentalUnitOfWork,
)
from car_rental.application.use_cases.rent_car import RentCarUseCase
from car_rental.infrastructure.settings import settings


class SqlAlchemyUnitOfWork:
    """Placeholder for the SQLAlchemy Unit of Work."""

    def __init__(self, *args, **kwargs):
        print(
            f"Initialized SqlAlchemyUnitOfWork with \
                session_factory: {kwargs['session_factory']}"
        )


class AppContainer(containers.DeclarativeContainer):
    """
    The main Dependency Injection container for the application.
    """

    config = providers.Configuration(pydantic_settings=[settings])

    db_session_factory = providers.Singleton(lambda: "postgresql_session_factory")

    rental_uow_factory = providers.Selector(
        config.app_env,
        test=providers.Factory(InMemoryUnitOfWork),
        prd=providers.Factory(SqlAlchemyUnitOfWork, session_factory=db_session_factory),
    )

    maintenance_uow_factory = providers.Selector(
        config.app_env,
        test=providers.Factory(InMemoryUnitOfWork),
        prd=providers.Factory(SqlAlchemyUnitOfWork, session_factory=db_session_factory),
    )

    rental_uow: providers.Provider[IRentalUnitOfWork] = rental_uow_factory
    maintenance_uow: providers.Provider[IMaintenanceUnitOfWork] = (
        maintenance_uow_factory
    )

    # --- Use Case Provider ---
    rent_car_use_case = providers.Factory(
        RentCarUseCase,
        uow=rental_uow,
    )

    # The container will inject dependencies into the modules listed here.
    wiring_config = containers.WiringConfiguration(
        modules=[
            # We now wire the router module instead of the use case directly.
            "car_rental.infrastructure.api.routers.rentals",
        ]
    )
