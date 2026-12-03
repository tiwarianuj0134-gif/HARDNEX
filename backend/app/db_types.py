"""
Cross-database compatible column types.

PostgreSQL has native UUID and ARRAY types; SQLite does not. This module
provides drop-in replacements that use the native PostgreSQL types when
running against PostgreSQL, and portable fallbacks (String / JSON) when
running against SQLite, so the app runs on either database without changes.
"""

import json
import uuid
from typing import Any

from sqlalchemy import String, JSON, TypeDecorator
from sqlalchemy.engine import Dialect


class GUID(TypeDecorator):
    """Platform-independent UUID column.

    Uses PostgreSQL's native UUID type when the dialect is PostgreSQL,
    otherwise stores the UUID as a 36-character string.
    """

    impl = String
    cache_ok = True

    def load_dialect_impl(self, dialect: Dialect):
        if dialect.name == "postgresql":
            # import lazily so SQLite-only setups don't need psycopg2
            from sqlalchemy.dialects.postgresql import UUID as PG_UUID

            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        return dialect.type_descriptor(String(36))

    def process_bind_param(self, value: Any, dialect: Dialect) -> Any:
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return str(value)
        return str(value)

    def process_result_value(self, value: Any, dialect: Dialect) -> Any:
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(value)


class StringArray(TypeDecorator):
    """Platform-independent array-of-strings column.

    Uses PostgreSQL's native ARRAY(String) when the dialect is PostgreSQL,
    otherwise stores the list as a JSON string.
    """

    impl = String
    cache_ok = True

    def load_dialect_impl(self, dialect: Dialect):
        if dialect.name == "postgresql":
            from sqlalchemy.dialects.postgresql import ARRAY as PG_ARRAY

            return dialect.type_descriptor(PG_ARRAY(String))
        # SQLite: store as JSON text
        return dialect.type_descriptor(String)

    def process_bind_param(self, value: Any, dialect: Dialect) -> Any:
        if value is None:
            return None
        if dialect.name == "postgresql":
            return list(value)
        # SQLite: serialize to JSON
        return json.dumps(list(value))

    def process_result_value(self, value: Any, dialect: Dialect) -> Any:
        if value is None:
            return None
        if dialect.name == "postgresql":
            return value
        # SQLite: deserialize from JSON
        if isinstance(value, (list, tuple)):
            return list(value)
        return json.loads(value)
