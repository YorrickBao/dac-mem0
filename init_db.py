"""Create the PostgreSQL databases required by the Mem0 server."""

from __future__ import annotations

import os
import time
from typing import Any

import psycopg
from psycopg import sql
from psycopg.errors import DuplicateDatabase

_CONNECT_ATTEMPTS = 30
_CONNECT_DELAY_SECONDS = 2
_VECTOR_EXTENSION_LOCK_ID = 4_474_167_700


def _required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} must be configured")
    return value


def _connection_kwargs(dbname: str) -> dict[str, Any]:
    return {
        "host": _required_env("POSTGRES_HOST"),
        "port": int(os.environ.get("POSTGRES_PORT", "5432")),
        "dbname": dbname,
        "user": _required_env("POSTGRES_USER"),
        "password": _required_env("POSTGRES_PASSWORD"),
    }


def _connect(dbname: str, *, autocommit: bool = False) -> psycopg.Connection[Any]:
    for attempt in range(1, _CONNECT_ATTEMPTS + 1):
        try:
            return psycopg.connect(
                **_connection_kwargs(dbname),
                autocommit=autocommit,
            )
        except psycopg.OperationalError:
            if attempt == _CONNECT_ATTEMPTS:
                raise
            print(
                f"PostgreSQL is unavailable; retrying ({attempt}/{_CONNECT_ATTEMPTS})",
                flush=True,
            )
            time.sleep(_CONNECT_DELAY_SECONDS)

    raise AssertionError("unreachable")


def _ensure_vector_extension(connection: psycopg.Connection[Any]) -> None:
    connection.execute(
        "SELECT pg_advisory_lock(%s)",
        (_VECTOR_EXTENSION_LOCK_ID,),
    )
    try:
        connection.execute("CREATE EXTENSION IF NOT EXISTS vector")
    finally:
        connection.execute(
            "SELECT pg_advisory_unlock(%s)",
            (_VECTOR_EXTENSION_LOCK_ID,),
        )


def _ensure_database(maintenance_db: str, app_db: str) -> None:
    with _connect(maintenance_db, autocommit=True) as connection:
        exists = connection.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (app_db,),
        ).fetchone()
        if exists is None:
            try:
                connection.execute(
                    sql.SQL("CREATE DATABASE {}").format(sql.Identifier(app_db))
                )
            except DuplicateDatabase:
                # Another bootstrap process may have created it after our check.
                pass

        _ensure_vector_extension(connection)


def _ensure_app_extensions(app_db: str) -> None:
    with _connect(app_db, autocommit=True) as connection:
        _ensure_vector_extension(connection)


def main() -> None:
    maintenance_db = _required_env("POSTGRES_DB")
    app_db = _required_env("APP_DB_NAME")
    _ensure_database(maintenance_db, app_db)
    _ensure_app_extensions(app_db)
    print("Mem0 PostgreSQL databases are ready", flush=True)


if __name__ == "__main__":
    main()
