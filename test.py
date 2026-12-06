
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

# Load .env from project root
ROOT_DIR = Path(__file__).resolve().parent
load_dotenv(ROOT_DIR / ".env")

# Read database URL
database_url = os.getenv("DATABASE_URL")

if not database_url:
    raise ValueError("DATABASE_URL not found in .env")

# Configure SQLAlchemy to use Psycopg 3
url = make_url(database_url)
url = url.set(drivername="postgresql+psycopg")

# Create database engine
engine = create_engine(
    url,
    pool_pre_ping=True
)

# Test connection
try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), current_user, NOW()")
        )

        database, user, timestamp = result.fetchone()

        print("Connected to Neon successfully!")
        print("Database:", database)
        print("User:", user)
        print("Time:", timestamp)

except Exception as error:
    print("Connection failed!")
    print(type(error).__name__, error)

finally:
    engine.dispose()
