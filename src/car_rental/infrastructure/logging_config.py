import logging
import sys

import structlog

from car_rental.infrastructure.settings import settings


def setup_logging():
    """
    Configures structured logging for the application.

    - In development (APP_ENV != 'prd'), logs are human-readable and colored.
    - In production (APP_ENV == 'prd'), logs are formatted as JSON for machine parsing.
    """
    shared_processors = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]

    if settings.app_env != "prd":
        # Human-readable logs for development
        processors = shared_processors + [
            structlog.dev.ConsoleRenderer(colors=True),
        ]
    else:
        # JSON logs for production
        processors = shared_processors + [
            structlog.processors.dict_tracebacks,
            structlog.processors.JSONRenderer(),
        ]

    structlog.configure(
        cache_logger_on_first_use=True,
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        processors=processors,
    )

    # Set the root logger level. You can make this configurable.
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
