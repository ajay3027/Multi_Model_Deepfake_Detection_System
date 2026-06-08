"""
Database configuration for Backend2
SQLAlchemy ORM configuration
"""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from pathlib import Path

# Database path
DATABASE_URL = f"sqlite:///{Path(__file__).parent.parent / 'deepfake.db'}"

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for models
Base = declarative_base()


def get_db():
    """Dependency for FastAPI to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ensure_detection_columns():
    """Add missing optional detection columns in SQLite if needed."""
    optional_columns = [
        ("risk_level", "TEXT"),
        ("model_used", "TEXT"),
        ("processing_time", "REAL"),
        ("verdict_reason", "TEXT"),
        ("fake_probability", "REAL"),
        ("real_probability", "REAL")
    ]

    with engine.begin() as conn:
        result = conn.execute(text("PRAGMA table_info(detections)"))
        existing = {row[1] for row in result.fetchall()}

        for column_name, column_type in optional_columns:
            if column_name not in existing:
                conn.execute(text(
                    f"ALTER TABLE detections ADD COLUMN {column_name} {column_type}"
                ))


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)

    try:
        ensure_detection_columns()
    except Exception:
        pass


if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {DATABASE_URL}")
