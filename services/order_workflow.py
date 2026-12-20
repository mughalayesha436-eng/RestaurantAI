
import streamlit as st

from services.order_service import create_order
from services.billing_service import generate_bill
from utils.receipt_generator import generate_receipt


def initialize_order_state():
    if "pending_order" not in st.session_state:
        st.session_state.pending_order = None

    if "completed_order" not in st.session_state:
        st.session_state.completed_order = None


def prepare_order(customer_name, phone, items):
    initialize_order_state()

    if st.session_state.pending_order is not None:
        raise ValueError("Please confirm or cancel the current order first.")

    st.session_state.pending_order = {
        "customer_name": customer_name,
        "phone": phone,
        "items": items
    }


def confirm_order():
    initialize_order_state()

    pending = st.session_state.pending_order

    if not pending:
        raise ValueError("There is no pending order to confirm.")

    order = create_order(
        customer_name=pending["customer_name"],
        phone=pending["phone"],
        items=pending["items"]
    )

    st.session_state.completed_order = order
    st.session_state.pending_order = None

    return order


def cancel_order():
    initialize_order_state()
    st.session_state.pending_order = None


def create_order_bill(
    discount=0,
    tax_rate=0,
    payment_method="Cash",
    distance_km=0
):
    initialize_order_state()

    order = st.session_state.completed_order

    if not order:
        raise ValueError("Please create an order before generating a bill.")

    bill = generate_bill(
        order=order,
        discount=discount,
        tax_rate=tax_rate,
        payment_method=payment_method,
        distance_km=distance_km
    )

    receipt_path = generate_receipt(bill, order)

    st.session_state.completed_order = None

    return bill, receipt_path
