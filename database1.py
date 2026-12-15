import os
from datetime import datetime
from urllib.parse import quote_plus
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

    # Fallback: individual env variables se URL banana
  # .env file se environment variables load karein
load_dotenv()
USER = os.environ["PGUSER"]
PASSWORD =quote_plus(os.environ["PGPASSWORD"])
HOST = os.environ["HOST"]
PORT = os.getenv("PORT", "5432")
DATABASE = os.environ["DATABASE"]

    
DATABASE_URL = (f"postgresql+psycopg2://{USER}:{PASSWORD}@{HOST}:{PORT}/{DATABASE}?sslmode=require")

# Serverless DB (jo idle hone par suspend ho sakta hai) ke liye pool_pre_ping=True zaroori hai
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class SaleRecord(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String(120), index=True, nullable=False)
    product_name = Column(String(120), nullable=False)
    unit_price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    discount_percent = Column(Float, nullable=False, default=0.0)

    subtotal = Column(Float, nullable=False)
    discount_amount = Column(Float, nullable=False)
    gst_amount = Column(Float, nullable=False)
    final_total = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def get_db_session1():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
