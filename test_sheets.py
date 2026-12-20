
from services.google_sheets import (
    connect_to_google_sheets,
    get_menu
)

try:
    spreadsheet = connect_to_google_sheets()

    print("Google Sheets connected successfully!")

    print("\nRestaurant Menu:")

    menu = get_menu()

    for item in menu:
        print(
            item["Item_Name"],
            "- Rs.",
            item["Price"]
        )

except Exception as error:
    print("Connection error:", error)
