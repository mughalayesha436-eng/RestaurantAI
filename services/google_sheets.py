
import gspread
import streamlit as st

from config import GOOGLE_SHEET_ID, GOOGLE_CREDENTIALS_FILE


@st.cache_resource
def connect_to_google_sheets():
    """Create and reuse the Google Sheets connection."""
    try:
        try:
            credentials = st.secrets["gcp_service_account"]
        except Exception:
            credentials = None

        if credentials:
            client = gspread.service_account_from_dict(
                dict(credentials)
            )
        else:
            client = gspread.service_account(
                filename=GOOGLE_CREDENTIALS_FILE
            )

        return client.open_by_key(GOOGLE_SHEET_ID)

    except Exception as error:
        raise Exception(
            f"Google Sheets connection failed: {error}"
        ) from error


def get_worksheet(sheet_name):
    spreadsheet = connect_to_google_sheets()

    try:
        return spreadsheet.worksheet(sheet_name)
    except Exception as error:
        raise Exception(
            f"Could not find worksheet '{sheet_name}': {error}"
        ) from error


@st.cache_data(ttl=60, show_spinner=False)
def get_sheet_data(sheet_name):
    """Cache sheet records for 60 seconds to reduce API reads."""
    worksheet = get_worksheet(sheet_name)
    return worksheet.get_all_records()


def clear_sheet_cache():
    """Clear cached sheet records after data changes."""
    get_sheet_data.clear()


def append_sheet_data(sheet_name, row_data):
    worksheet = get_worksheet(sheet_name)

    worksheet.append_row(
        row_data,
        value_input_option="USER_ENTERED"
    )

    clear_sheet_cache()
    return True


def update_sheet_cell(sheet_name, row, column, value):
    worksheet = get_worksheet(sheet_name)

    worksheet.update_cell(row, column, value)

    clear_sheet_cache()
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
