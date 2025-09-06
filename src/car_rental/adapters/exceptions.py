# Defines custom exceptions related to infrastructure
# failures (e.g., database, external APIs).


class InfrastructureException(Exception):
    """Base class for all infrastructure-related exceptions."""


class DatabaseConnectionError(InfrastructureException):
    """Raised when the application cannot connect to the database."""


class ApiCommunicationError(InfrastructureException):
    """Raised for issues communicating with a third-party API."""
