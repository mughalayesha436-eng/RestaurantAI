
from datetime import datetime
from uuid import uuid4
import math

from services.google_sheets import add_bill
from config import DELIVERY_RATE_PER_KM


def generate_bill(
    order,
    discount=0,
    tax_rate=0,
    payment_method="Cash",
    distance_km=0
):
    """Generate and save a bill for a confirmed order."""

    if not order or "Subtotal" not in order:
        raise ValueError("A valid order is required.")

    subtotal = float(order["Subtotal"])
    discount = float(discount)
    tax_rate = float(tax_rate)
    distance_km = float(distance_km)
    delivery_rate = float(DELIVERY_RATE_PER_KM)

    values = [subtotal, discount, tax_rate, distance_km, delivery_rate]

    if not all(math.isfinite(value) for value in values):
        raise ValueError("Billing values must be valid numbers.")

    if subtotal < 0:
        raise ValueError("Subtotal cannot be negative.")

    if discount < 0 or discount > subtotal:
        raise ValueError("Discount must be between zero and subtotal.")

    if tax_rate < 0:
        raise ValueError("Tax rate cannot be negative.")

    if distance_km < 0:
        raise ValueError("Delivery distance cannot be negative.")

    if delivery_rate < 0:
        raise ValueError("Delivery rate cannot be negative.")

    if payment_method not in ("Cash", "Card", "Online"):
        raise ValueError("Invalid payment method.")

    taxable_amount = subtotal - discount
    tax = taxable_amount * tax_rate / 100
    delivery_charge = distance_km * delivery_rate
    grand_total = taxable_amount + tax + delivery_charge

    bill_id = "BILL-" + uuid4().hex[:8].upper()
    bill_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    bill = {
        "Bill_ID": bill_id,
        "Order_ID": order["Order_ID"],
        "Bill_Date": bill_date,
        "Subtotal": round(subtotal, 2),
        "Discount": round(discount, 2),
        "Tax": round(tax, 2),
        "Delivery_Distance_KM": round(distance_km, 2),
        "Delivery_Charge": round(delivery_charge, 2),
        "Grand_Total": round(grand_total, 2),
        "Payment_Method": payment_method
    }

    add_bill([
        bill["Bill_ID"],
        bill["Order_ID"],
        bill["Bill_Date"],
        bill["Subtotal"],
        bill["Discount"],
        bill["Tax"],
        bill["Delivery_Distance_KM"],
        bill["Delivery_Charge"],
        bill["Grand_Total"],
        bill["Payment_Method"]
    ])

    return bill
