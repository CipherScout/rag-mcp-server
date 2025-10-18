"""Automatic database migration runner for server startup.

This module runs Alembic migrations automatically when the server starts,
ensuring the database schema is up-to-date before the application begins.
"""

from __future__ import annotations

import sys
from pathlib import Path

from alembic import command
from alembic.config import Config
import structlog

logger = structlog.get_logger(__name__)


def run_migrations() -> None:
    """Run database migrations using Alembic.

    Executes `alembic upgrade head` to apply all pending migrations.
    Logs migration start/completion and raises exceptions on failure
    to prevent server startup with an outdated schema.

    Raises:
        Exception: If migrations fail for any reason (connection errors,
                   migration errors, etc.)
    """
    try:
        logger.info("Starting database migrations")

        # Get path to alembic.ini (in server directory)
        server_dir = Path(__file__).parent
        alembic_ini_path = server_dir / "alembic.ini"

        if not alembic_ini_path.exists():
            raise FileNotFoundError(f"alembic.ini not found at {alembic_ini_path}")

        # Configure Alembic
        alembic_cfg = Config(str(alembic_ini_path))

        # Run migrations to head
        command.upgrade(alembic_cfg, "head")

        logger.info("Database migrations completed successfully")

    except Exception as e:
        logger.error("Database migration failed", error=str(e), exc_info=True)
        raise SystemExit(
            f"Failed to run database migrations: {e}\n"
            "Server startup aborted to prevent running with outdated schema."
        ) from e


if __name__ == "__main__":
    # Allow running migrations directly via: python -m server.migration_runner
    run_migrations()
