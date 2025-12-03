from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# OPTIMIZATION: Production Pool Settings
engine = create_async_engine(
    settings.SQLALCHEMY_DATABASE_URI,
    echo=False, # Disable SQL echoing in prod to save I/O
    future=True,
    pool_size=20,          # Baseline number of connections
    max_overflow=10,       # How many extra connections to spike
    pool_timeout=30,       # Wait 30s for a connection before error
    pool_pre_ping=True,    # Check connection health before using (prevents stale connection errors)
)

SessionLocal = sessionmaker(
    bind=engine, 
    class_=AsyncSession, 
    expire_on_commit=False, 
    autoflush=False
)