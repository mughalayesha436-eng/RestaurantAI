
from datetime import datetime
from uuid import uuid4

from services.google_sheets import add_order, get_menu


def create_order(customer_name, phone, items):
    """
    Create an order containing multiple menu items.

    items format:
    [
        {"item_id": 101, "quantity": 2},
        {"item_id": 104, "quantity": 1}
    ]
    """

    if not customer_name or not customer_name.strip():
        raise ValueError("Customer name is required.")

    if not items:
        raise ValueError("Order must contain at least one item.")

    menu = get_menu()

    order_id = "ORD-" + uuid4().hex[:8].upper()
    order_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    order_rows = []
    subtotal = 0

    for item in items:

        item_id = int(item["item_id"])
        quantity = int(item["quantity"])

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        menu_item = next(
            (
                product for product in menu
                if str(product.get("Item_ID", "")).strip() == str(item_id)
            ),
            None
        )

        if menu_item is None:
            raise ValueError(f"Menu item {item_id} was not found.")

        if str(menu_item.get("Available", "")).strip().lower() not in (
            "yes", "true", "1", "available"
        ):
            raise ValueError(
                f"{menu_item['Item_Name']} is currently unavailable."
            )

        item_name = menu_item["Item_Name"]
        unit_price = float(menu_item["Price"])
        line_total = unit_price * quantity

        subtotal += line_total

        order_rows.append([
            order_id,
            order_date,
            customer_name.strip(),
            phone.strip(),
            item_id,
            item_name,
            quantity,
            unit_price,
            line_total
        ])

    # Save all items only after the complete order is validated.
    for row in order_rows:
        add_order(row)

    return {
        "Order_ID": order_id,
        "Customer_Name": customer_name.strip(),
        "Phone": phone.strip(),
        "Items": [
            {
                "Item_Name": row[5],
                "Quantity": row[6],
                "Unit_Price": row[7],
                "Total": row[8]
            }
            for row in order_rows
        ],
        "Subtotal": subtotal,
        "Order_Date": order_date
    }
