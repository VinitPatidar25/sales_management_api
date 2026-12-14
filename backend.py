from sqlalchemy.orm import Session
from database1 import SaleRecord,init_db    
from Calculator import calculate_sale_totals, summarize_sales

class SalesBackend:
    """Database operations aur business calculations ka backend coordinator."""

    def __init__(self, db: Session):
        self.db = db

    def record_sale(
        self,
        customer_name: str,
        product_name: str,
        unit_price: float,
        quantity: int,
        discount_percent: float = 0.0,
    ) -> SaleRecord:
        # 1. Calculation module se values nikalna
        calc = calculate_sale_totals(
            unit_price=unit_price,
            quantity=quantity,
            discount_percent=discount_percent,
        )

        # 2. Database record banana aur MySQL mein save karna
        sale_row = SaleRecord(
            customer_name=customer_name,
            product_name=product_name,
            unit_price=round(unit_price, 2),
            quantity=quantity,
            discount_percent=discount_percent,
            subtotal=calc.subtotal,
            discount_amount=calc.discount_amount,
            gst_amount=calc.gst_amount,
            final_total=calc.final_total,
        )

        self.db.add(sale_row)
        self.db.commit()
        self.db.refresh(sale_row)
        return sale_row

    def fetch_sales_dashboard(self) -> dict:
        # 1. Database se saare sales records lana
        records = self.db.query(SaleRecord).order_by(SaleRecord.id.desc()).all()

        # 2. Calculation module se summary nikalna
        summary = summarize_sales(records)

        return {
            "summary": summary,
            "records": records,
        }
