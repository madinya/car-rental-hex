from dependency_injector import containers, providers

# --- IMPORT OUR NEW ADAPTER ---
from car_rental.adapters.memory.repositories import InMemoryUnitOfWork
from car_rental.application.ports.unit_of_work import (
    IMaintenanceUnitOfWork,
    IRentalUnitOfWork,
)
from car_rental.infrastructure.settings import settings

# --- Placeholder Adapters ---
# The InMemoryUnitOfWork is now a real implementation.
# The SQLAlchemy one remains a placeholder for now.


class SqlAlchemyUnitOfWork:
    """Placeholder for the SQLAlchemy Unit of Work."""

    def __init__(self, *args, **kwargs):
        # CORRECTED: Access the session_factory from kwargs, not args.
        print(
            f"Initialized SqlAlchemyUnitOfWork with \
            session_factory: {kwargs['session_factory']}"
        )


class AppContainer(containers.DeclarativeContainer):
    """
    The main Dependency Injection container for the application.
    """

    # --- Configuration ---
    config = providers.Configuration(pydantic_settings=[settings])

    # --- Database Session (future use) ---
    db_session_factory = providers.Singleton(lambda: "postgresql_session_factory")

    # --- Unit of Work Providers with Switching Logic ---
    rental_uow_factory = providers.Selector(
        config.app_env,
        # If app_env is 'test', provide the REAL in-memory implementation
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
    wiring_config = containers.WiringConfiguration(
        modules=[
            "car_rental.application.use_cases.rent_car",
        ]
    )

    rental_uow: providers.Provider[IRentalUnitOfWork] = rental_uow_factory
    maintenance_uow: providers.Provider[IMaintenanceUnitOfWork] = (
        maintenance_uow_factory
    )
