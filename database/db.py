"""SQLAlchemy engine, session management, and audit-log helper."""
from contextlib import contextmanager
from typing import Any, Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import Base, AuditLog

DB_URL = "sqlite:///cybergrc.db"

engine = create_engine(
    DB_URL,
    echo=False,
    future=True,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def init_db() -> None:
    """Create all tables if they do not exist."""
    Base.metadata.create_all(engine)


@contextmanager
def get_session() -> Iterator[Any]:
    """Yield a session and commit on clean exit; roll back on error."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def log_change(
    session: Any,
    username: str,
    entity_type: str,
    entity_id: int | None,
    field_changed: str,
    old_value: Any,
    new_value: Any,
) -> None:
    """Append an immutable AuditLog row for a field-level change."""
    session.add(
        AuditLog(
            username=username,
            entity_type=entity_type,
            entity_id=entity_id,
            field_changed=field_changed,
            old_value=str(old_value),
            new_value=str(new_value),
        )
    )
