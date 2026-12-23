from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.config import DATABASE_URL
from backend.app.models import Base


if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not configured in the .env file")


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

