
from services.google_sheets import (
    get_menu,
    get_orders,
    get_inventory,
    get_bills
)


def get_restaurant_data():
    """Retrieve all restaurant information from Google Sheets."""

    return {
        "menu": get_menu(),
        "orders": get_orders(),
        "inventory": get_inventory(),
        "bills": get_bills()
    }


def format_restaurant_data():
    """Convert restaurant data into readable text for the AI."""

    data = get_restaurant_data()

    sections = []

    for section_name, records in data.items():
        sections.append(f"\n{section_name.upper()}:")

        if not records:
            sections.append("No records available.")
            continue

        for record in records:
            details = ", ".join(
                f"{key}: {value}"
                for key, value in record.items()
            )
            sections.append(details)

    return "\n".join(sections)


def get_menu_information():
    return get_menu()


def get_order_information():
    return get_orders()


def get_inventory_information():
    return get_inventory()


def get_bill_information():
    return get_bills()
