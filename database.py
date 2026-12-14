import os
from urllib.parse import quote_plus
from sqlalchemy import create_engine, Column, Integer, String,Float, DateTime
import datetime
from zoneinfo import ZoneInfo
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

MYSQL_USER = os.environ["MYSQL_USER"]
MYSQL_PASSWORD = quote_plus(os.environ["MYSQL_PASSWORD"])
MYSQL_HOST = os.environ["MYSQL_HOST"]
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
MYSQL_DB = os.environ["MYSQL_DB"]
DATABASE_URL = (
    f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
    f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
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
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.now(ZoneInfo("Asia/Kolkata")), nullable=False)

def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def get_db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()