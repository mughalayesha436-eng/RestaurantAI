
from services.google_sheets import get_inventory, get_worksheet


def get_all_inventory():
    """Retrieve all inventory records."""
    return get_inventory()


def get_low_stock_items():
    """Find ingredients at or below their minimum stock level."""

    inventory = get_inventory()
    low_stock = []

    for item in inventory:
        quantity = float(item.get("Quantity", 0))
        minimum = float(item.get("Minimum_Stock", 0))

        if quantity <= minimum:
            low_stock.append(item)

    return low_stock


def update_inventory(ingredient_id, new_quantity):
    """Update the quantity of an existing ingredient."""

    if new_quantity < 0:
        raise ValueError("Inventory quantity cannot be negative.")

    inventory = get_inventory()

    for row_number, item in enumerate(inventory, start=2):
        if str(item.get("Ingredient_ID", "")).strip() == str(ingredient_id).strip():

            worksheet = get_worksheet("Inventory")

            # Quantity is in column C
            worksheet.update_cell(row_number, 3, new_quantity)

            return {
                "Ingredient_ID": ingredient_id,
                "Ingredient_Name": item.get("Ingredient_Name"),
                "New_Quantity": new_quantity,
                "Unit": item.get("Unit")
            }

    raise ValueError("Ingredient ID was not found.")


def get_inventory_summary():
    """Create a readable stock summary."""

    inventory = get_inventory()

    if not inventory:
        return "No inventory records found."

    summary = []

    for item in inventory:
        summary.append(
            f"{item.get('Ingredient_Name')}: "
            f"{item.get('Quantity')} {item.get('Unit')}"
        )

    return "\n".join(summary)
