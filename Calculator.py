from dataclasses import dataclass

DEFAULT_GST_RATE = 0.18  # 18%


@dataclass(frozen=True)
class SaleCalculation:
    subtotal: float
    discount_amount: float
    gst_amount: float
    final_total: float


def calculate_sale_totals(
    unit_price: float,
    quantity: int,
    discount_percent: float = 0.0,
    gst_rate: float = DEFAULT_GST_RATE,
) -> SaleCalculation:
    """Single sale ke subtotal, discount, GST, aur final total ka calculation."""
    subtotal = unit_price * quantity
    discount_amount = (subtotal * discount_percent) / 100.0
    taxable_amount = subtotal - discount_amount
    gst_amount = taxable_amount * gst_rate
    final_total = taxable_amount + gst_amount

    return SaleCalculation(
        subtotal=round(subtotal, 2),
        discount_amount=round(discount_amount, 2),
        gst_amount=round(gst_amount, 2),
        final_total=round(final_total, 2),
    )


def summarize_sales(sales_records: list) -> dict:
    """Database se aaye records par dashboard summary metrics nikalta hai."""
    total_revenue = sum(item.final_total for item in sales_records)
    total_gst_collected = sum(item.gst_amount for item in sales_records)
    total_items_sold = sum(item.quantity for item in sales_records)

    return {
        "total_orders": len(sales_records),
        "total_items_sold": total_items_sold,
        "total_revenue": round(total_revenue, 2),
        "total_gst_collected": round(total_gst_collected, 2),
    }
