import asyncio
from typing import Annotated

from sqlalchemy import String, text, create_engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from config import settings

sync_engine = create_engine(
    settings.DATABASE_psycopg,
    echo=False
)

async_engine = create_async_engine(
    settings.DATABASE_asyncpg,
    echo=False
)

session_factory = sessionmaker(sync_engine)
async_session_factory = async_sessionmaker(async_engine)
