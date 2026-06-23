from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.config import settings

"""
Engine that manages the connection pool
"""
engine = create_async_engine(settings.DATABASE_URL)

"""
Local session factory that will be used to create session objects
"""
session_factory = async_sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass
