from car_rental.adapters.memory.repositories import InMemoryUnitOfWork

# --- Note: We import the placeholder for comparison in the second test ---
from car_rental.infrastructure.container import AppContainer, SqlAlchemyUnitOfWork


def test_container_provides_in_memory_uow_for_test_env():
    """
    Verify that the DI container correctly provides the InMemoryUnitOfWork
    when its config is overridden to 'test'.
    """
    # Arrange: Create the container instance
    container = AppContainer()

    # Act & Assert: Use the override context manager to temporarily set app_env
    with container.config.app_env.override("test"):
        # Get the provider for the rental UoW inside the overridden context
        rental_uow = container.rental_uow()

        # Check that the provided instance is the in-memory version
        assert isinstance(rental_uow, InMemoryUnitOfWork)


def test_container_provides_sqlalchemy_uow_for_prd_env():
    """
    Verify that the DI container provides the (placeholder) SqlAlchemyUnitOfWork
    by default when the environment is 'prd'.
    """
    # Arrange: Create the container instance
    container = AppContainer()

    # Act: Get the provider for the rental UoW (should use default 'prd' env)
    rental_uow = container.rental_uow()

    # Assert: Check that the provided instance is the SQLAlchemy version
    # Note: We are testing against our placeholder class for now.
    assert isinstance(rental_uow, SqlAlchemyUnitOfWork)
