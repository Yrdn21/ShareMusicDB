import os
from dotenv import load_dotenv
from sqlmodel import SQLModel, Session, create_engine

load_dotenv()

database_url = (os.getenv("DATABASE_URL") or "").strip()

if not database_url:
    # Fallback local/temporal si no está definida DATABASE_URL
    database_url = "sqlite:////tmp/album.db"
elif database_url.startswith("postgres://"):
    # Normaliza postgres:// a postgresql:// por compatibilidad con SQLAlchemy
    database_url = database_url.replace("postgres://", "postgresql://", 1)

connect_args = {}
pool_pre_ping = False

if database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
elif database_url.startswith("postgresql://"):
    if "sslmode=" not in database_url:
        sep = "&" if "?" in database_url else "?"
        database_url = f"{database_url}{sep}sslmode=require"
    pool_pre_ping = True

engine = create_engine(
    database_url,
    connect_args=connect_args,
    pool_pre_ping=pool_pre_ping,
)


def create_db_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session