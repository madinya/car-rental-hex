from dependency_injector import containers, providers
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from car_rental.adapters.api.background_check import HttpBackgroundCheckAdapter
from car_rental.adapters.db.sqlalchemy_mappers import start_mappers
from car_rental.adapters.db.sqlalchemy_repositories import SqlAlchemyUnitOfWork
from car_rental.adapters.memory.repositories import InMemoryUnitOfWork
from car_rental.application.ports.external_services import BackgroundCheckPort
from car_rental.application.ports.unit_of_work import (
    IMaintenanceUnitOfWork,
    IRentalUnitOfWork,
)

# --- Import the use case for type hinting ---
from car_rental.application.use_cases.rent_car import RentCarUseCase
from car_rental.infrastructure.settings import settings


class AppContainer(containers.DeclarativeContainer):
    """
    The main Dependency Injection container for the application.
    """

    config = providers.Configuration(pydantic_settings=[settings])

    db_engine = providers.Singleton(create_async_engine, url=config.database_url)
    db_session_factory = providers.Singleton(async_sessionmaker, bind=db_engine)

    mappers = providers.Callable(start_mappers)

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
    maintenance_uow: providers.Provider[IMaintenanceUnitOfWork] = maintenance_uow_factory

    # --- Use Case Provider with Type Annotation ---
    rent_car_use_case: providers.Provider[RentCarUseCase] = providers.Factory(
        RentCarUseCase, uow=rental_uow
    )

    # --- External Service Provider ---
    background_check_service: providers.Provider[BackgroundCheckPort] = providers.Factory(
        HttpBackgroundCheckAdapter,
        base_url=config.background_check_api_url,
        api_key=config.background_check_api_key,
    )

    wiring_config = containers.WiringConfiguration(
        modules=[
            "car_rental.infrastructure.api.routers.rentals",
        ]
    )
