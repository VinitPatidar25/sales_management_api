from contextlib import asynccontextmanager
import os
from fastapi import FastAPI, Depends, HTTPException, Header, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from database1 import SaleRecord, SaleRecord, init_db, get_db_session1
from backend import SalesBackend


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield
# 1. File ke upar: Environment variable se API key read karein
API_KEY = os.getenv("APP_API_KEY", "").strip()


async def verify_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")):
    if not API_KEY:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="APP_API_KEY is not configured on the server",
        )
    if not x_api_key or x_api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-API-Key header",
        )
    return x_api_key




app = FastAPI(title="Sales API -> Backend -> MySQL", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SaleInput(BaseModel):
    customer_name: str = Field(..., min_length=2)
    product_name: str = Field(..., min_length=1)
    unit_price: float = Field(..., gt=0)
    quantity: int = Field(..., gt=0)
    discount_percent: float = Field(default=0.0, ge=0, le=100)


def get_sales_backend(db: Session = Depends(get_db_session1)) -> SalesBackend:
    """API layer ko SalesBackend instance provide karta hai."""
    return SalesBackend(db)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Sales API"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/api/sales/", dependencies=[Depends(verify_api_key)])
def create_sale_api(
    payload: SaleInput,
    sales_backend: SalesBackend = Depends(get_sales_backend),
):
    saved_sale = sales_backend.record_sale(
        customer_name=payload.customer_name,
        product_name=payload.product_name,
        unit_price=payload.unit_price,
        quantity=payload.quantity,
        discount_percent=payload.discount_percent,
    )
    return {"message": "Sale recorded successfully!", "data": saved_sale}


@app.get("/api/sales/", dependencies=[Depends(verify_api_key)])
def list_sales_api(
    sales_backend: SalesBackend = Depends(get_sales_backend),
):
    return sales_backend.fetch_sales_dashboard()
@app.put("/api/sales/{sale_id}/", dependencies=[Depends(verify_api_key)])
def update_sale_api(
    sale_id: int,
    payload: SaleInput,
    sales_backend: SalesBackend = Depends(get_sales_backend),
):
    # 1. Pehle sale record ko fetch karein
    sale_record = sales_backend.db.query(SaleRecord).filter(SaleRecord.id == sale_id).first()
    if not sale_record:
        raise HTTPException(status_code=404, detail="Sale record not found")
@app.delete("/api/sales/{sale_id}/", dependencies=[Depends(verify_api_key)])
def delete_sale_api(
    sale_id: int,
    sales_backend: SalesBackend = Depends(get_sales_backend),
):
    # 1. Pehle sale record ko fetch karein
    sale_record = sales_backend.db.query(SaleRecord).filter(SaleRecord.id == sale_id).first()
    if not sale_record:
        raise HTTPException(status_code=404, detail="Sale record not found")

    # 2. Record ko delete karein
    sales_backend.db.delete(sale_record)
    sales_backend.db.commit()

    return {"message": "Sale record deleted successfully!"}
