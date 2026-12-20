
import gspread
from config import GOOGLE_SHEET_ID, GOOGLE_CREDENTIALS_FILE


def connect_to_google_sheets():
    """Connect to the restaurant Google Spreadsheet."""
    try:
        client = gspread.service_account(
            filename=GOOGLE_CREDENTIALS_FILE
        )
        spreadsheet = client.open_by_key(GOOGLE_SHEET_ID)
        return spreadsheet

    except Exception as error:
        raise Exception(
            f"Google Sheets connection failed: {error}"
        )


def get_worksheet(sheet_name):
    """Get a worksheet by its exact tab name."""
    spreadsheet = connect_to_google_sheets()

    try:
        return spreadsheet.worksheet(sheet_name)
    except Exception as error:
        raise Exception(
            f"Could not find worksheet '{sheet_name}': {error}"
        )


def get_sheet_data(sheet_name):
    """Read all records from a worksheet."""
    worksheet = get_worksheet(sheet_name)
    return worksheet.get_all_records()


def append_sheet_data(sheet_name, row_data):
    """Append a new row to a worksheet."""
    worksheet = get_worksheet(sheet_name)
    worksheet.append_row(row_data, value_input_option="USER_ENTERED")
    return True


def update_sheet_cell(sheet_name, row, column, value):
    """Update a specific cell."""
    worksheet = get_worksheet(sheet_name)
    worksheet.update_cell(row, column, value)
    return True


def get_menu():
    return get_sheet_data("Menu")


def get_orders():
    return get_sheet_data("Orders")


def get_inventory():
    return get_sheet_data("Inventory")


def get_bills():
    return get_sheet_data("Bills")


def add_order(row_data):
    return append_sheet_data("Orders", row_data)


def add_bill(row_data):
    return append_sheet_data("Bills", row_data)
