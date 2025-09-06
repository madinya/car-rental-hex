from dependency_injector import containers, providers

from car_rental.application.ports.unit_of_work import (
    IMaintenanceUnitOfWork,
    IRentalUnitOfWork,
)
from car_rental.infrastructure.settings import settings

# --- Placeholder Adapters ---
# These are dummy classes. We will implement the real ones in Epic 2.


class InMemoryUnitOfWork:
    """Placeholder for the in-memory Unit of Work."""

    def __init__(self, *args, **kwargs):
        print("Initialized InMemoryUnitOfWork")


class SqlAlchemyUnitOfWork:
    """Placeholder for the SQLAlchemy Unit of Work."""

    def __init__(self, *args, **kwargs):
        print(f"Initialized SqlAlchemyUnitOfWork with session_factory: {args[0]}")


class AppContainer(containers.DeclarativeContainer):
    """
    The main Dependency Injection container for the application.
    """

    # --- Configuration ---
    # Load settings from our settings module
    config = providers.Configuration(pydantic_settings=[settings])

    # --- Database Session (future use) ---
    # This provider will create the SQLAlchemy session factory when needed.
    db_session_factory = providers.Singleton(
        # TODO: Replace with actual session factory creation logic
        lambda: "postgresql_session_factory"
    )

    # --- Unit of Work Providers with Switching Logic ---
    # The container checks the app_env and provides the correct UoW implementation.

    rental_uow_factory = providers.Selector(
        config.app_env,
        # If app_env is 'test', provide the in-memory implementation
        test=providers.Factory(
            InMemoryUnitOfWork,
        ),
        # For any other environment ('prd'), provide the SQLAlchemy implementation
        prd=providers.Factory(
            SqlAlchemyUnitOfWork,
            session_factory=db_session_factory,
        ),
    )

    # Use the same logic for the maintenance UoW
    maintenance_uow_factory = providers.Selector(
        config.app_env,
        test=providers.Factory(InMemoryUnitOfWork),
        prd=providers.Factory(SqlAlchemyUnitOfWork, session_factory=db_session_factory),
    )

    # --- Final Wiring ---
    # We wire the factory providers to the abstract port interfaces.
    # When a use case asks for IRentalUnitOfWork, the container will run the factory
    # and provide the correct concrete instance.
    wiring_config = containers.WiringConfiguration(
        modules=[
            # We will add our use case modules here in the next epic.
            # "car_rental.application.use_cases.rent_car",
        ]
    )

    rental_uow: providers.Provider[IRentalUnitOfWork] = rental_uow_factory
    maintenance_uow: providers.Provider[IMaintenanceUnitOfWork] = (
        maintenance_uow_factory
    )
