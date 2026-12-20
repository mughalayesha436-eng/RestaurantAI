import json
import hashlib
import streamlit as st
import streamlit.components.v1 as components

from config import DELIVERY_RATE_PER_KM
from utils.voice import transcribe_audio
from models.model_router import get_ai_response
from services.restaurant_service import get_restaurant_data
from services.order_workflow import (
    initialize_order_state,
    prepare_order,
    confirm_order,
    cancel_order,
    create_order_bill,
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="RestaurantAI",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Welcome to RestaurantAI! "
                "I can help you explore our menu, check prices, "
                "and place your order. How can I help?"
            ),
        }
    ]

initialize_order_state()


# ==========================================
# PREMIUM DARK DESIGN
# ==========================================

st.markdown(
    """
    <style>
    .stApp {
        background-color: #111111;
        color: #f5f5f5;
    }

    [data-testid="stSidebar"] {
        background-color: #191919;
        border-right: 1px solid #303030;
    }

    [data-testid="stHeader"] {
        background-color: #111111;
    }

    h1, h2, h3, h4 {
        color: #ffffff !important;
    }

    p, label, span {
        color: #dedede;
    }

    .hero-box {
        background: linear-gradient(135deg, #202020, #171717);
        padding: 30px;
        border-radius: 16px;
        border: 1px solid #383838;
        margin-bottom: 22px;
    }

    .hero-title {
        font-size: 30px;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 8px;
    }

    .hero-subtitle {
        color: #b7b7b7;
        font-size: 15px;
    }

    div[data-testid="stChatMessage"] {
        background-color: #1e1e1e;
        border: 1px solid #333333;
        border-radius: 14px;
        padding: 15px;
        margin-bottom: 12px;
    }

    [data-testid="stExpander"] {
        background-color: #1b1b1b;
        border: 1px solid #363636;
        border-radius: 12px;
    }

    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input {
        background-color: #252525;
        color: #ffffff;
        border: 1px solid #444444;
        border-radius: 9px;
    }

    [data-testid="stSelectbox"] > div {
        background-color: #252525;
        border-radius: 9px;
    }

    .stButton button,
    .stFormSubmitButton button {
        background-color: #8b2635;
        color: #ffffff;
        border: 1px solid #a33343;
        border-radius: 9px;
        font-weight: 600;
        min-height: 42px;
    }

    .stButton button:hover,
    .stFormSubmitButton button:hover {
        background-color: #a83243;
        color: #ffffff;
        border-color: #c14a59;
    }

    [data-testid="stDownloadButton"] button {
        background-color: #8b2635;
        color: white;
        border-radius: 9px;
    }

    [data-testid="stTextInput"] input {
        min-height: 48px;
        background-color: #252525;
        color: #ffffff;
        border: 1px solid #444444;
        border-radius: 10px;
    }

    [data-testid="stHorizontalBlock"] {
        align-items: end;
    }

    /* Compact voice-input control: keep the microphone icon, hide its timer text. */
    [data-testid="stAudioInput"] {
        width: 54px !important;
        min-width: 54px !important;
    }

    [data-testid="stAudioInput"] button {
        width: 54px !important;
        min-width: 54px !important;
        height: 48px !important;
        min-height: 48px !important;
        padding: 0 !important;
        justify-content: center !important;
        overflow: hidden !important;
        font-size: 0 !important;
        background-color: #252525 !important;
        color: #f5f5f5 !important;
        border: 1px solid #444444 !important;
        border-radius: 10px !important;
    }

    [data-testid="stAudioInput"] button svg {
        width: 18px !important;
        height: 18px !important;
        flex-shrink: 0 !important;
    }

    [data-testid="stAudioInput"] button:hover {
        border-color: #a33343 !important;
        color: #ffffff !important;
    }

    hr {
        border-color: #333333;
    }

    footer {
        visibility: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# LOAD GOOGLE SHEETS DATA
# ==========================================

try:
    restaurant_data = get_restaurant_data()

except Exception as error:
    st.error(f"Unable to connect to restaurant data: {error}")
    st.stop()


# Only menu information is provided to customer-facing AI.

menu_items = restaurant_data.get("menu", [])

available_items = [
    item for item in menu_items
    if str(item.get("Available", "")).strip().lower()
    in ("yes", "true", "1", "available")
]


def prepare_menu_context(items):
    sections = []

    for item in items:
        sections.append(
            f"Item: {item.get('Item_Name', 'Unknown')}, "
            f"Price: Rs. {item.get('Price', 'Not listed')}, "
            f"Availability: {item.get('Available', 'Unknown')}"
        )

    return "\n".join(sections)


restaurant_context = (
    "You are RestaurantAI, a helpful customer-facing restaurant assistant. "
    "Answer in English. Be polite, clear and concise. "
    "Use only the following menu information for menu questions. "
    "Never invent menu items, prices or availability. "
    "Do not reveal private customer orders, phone numbers, bills, "
    "inventory records or internal restaurant information. "

    "\n\nDELIVERY POLICY:\n"
    f"Delivery charges are Rs. {DELIVERY_RATE_PER_KM} per kilometre. "
    "Calculate delivery charges by multiplying the distance in kilometres "
    "by the rate. If the customer asks for the general delivery rate, "
    "state the per-kilometre rate. Do not claim delivery is free or fixed. "

    "\n\nRESTAURANT MENU:\n"
    + prepare_menu_context(menu_items)
)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🍽️ RestaurantAI")

    st.caption("Your restaurant assistant")

    st.divider()

    st.subheader("AI Settings")

    selected_provider = st.selectbox(
        "AI Provider",
        [
            "Automatic",
            "Groq",
            "Gemini",
            "Hugging Face (Local)",
        ],
    )

    st.divider()

    if st.button("＋ New Chat", use_container_width=True):

        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Welcome to RestaurantAI! "
                    "How can I help you today?"
                ),
            }
        ]

        st.rerun()

    st.divider()

    st.caption("RestaurantAI · Customer Assistant")


# ==========================================
# MAIN HEADER
# ==========================================

st.markdown(
    """
    <div class="hero-box">
        <div class="hero-title">Welcome to RestaurantAI</div>
        <div class="hero-subtitle">
            Explore our menu, ask questions and place your order.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# CUSTOMER MENU
# ==========================================

with st.expander("View Our Menu", expanded=False):

    if available_items:

        for item in available_items:

            item_name = item.get("Item_Name", "Menu item")
            price = item.get("Price", "Not listed")

            st.markdown(
                f"**{item_name}**  —  Rs. {price}"
            )

    else:
        st.info("No menu items are currently available.")


# ==========================================
# CUSTOMER ORDER FORM
# ==========================================

with st.expander("Place an Order", expanded=False):

    if not available_items:

        st.info("There are currently no available menu items.")

    else:

        with st.form("customer_order_form"):

            customer_name = st.text_input(
                "Your Name",
                placeholder="Enter your name",
            )

            phone = st.text_input(
                "Phone Number",
                placeholder="Enter your contact number",
            )

            st.markdown("**Choose your items**")

            selected_items = []

            for item in available_items:

                item_name = item["Item_Name"]
                item_id = int(item["Item_ID"])
                price = float(item["Price"])

                quantity = st.number_input(
                    f"{item_name} — Rs. {price:.2f}",
                    min_value=0,
                    max_value=50,
                    value=0,
                    step=1,
                    key=f"customer_quantity_{item_id}",
                )

                if quantity > 0:

                    selected_items.append(
                        {
                            "item_id": item_id,
                            "quantity": int(quantity),
                        }
                    )

            submit_order = st.form_submit_button(
                "Prepare My Order",
                use_container_width=True,
            )

            if submit_order:

                if not customer_name.strip():

                    st.error("Please enter your name.")

                elif not selected_items:

                    st.error("Please select at least one item.")

                else:

                    try:

                        prepare_order(
                            customer_name,
                            phone,
                            selected_items,
                        )

                        st.success(
                            "Your order is ready for review."
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(str(error))


# ==========================================
# ORDER REVIEW
# ==========================================

pending = st.session_state.pending_order

if pending:

    st.divider()

    st.subheader("Review Your Order")

    menu_lookup = {
        int(item["Item_ID"]): item
        for item in available_items
    }

    order_total = 0

    for item in pending["items"]:

        product = menu_lookup.get(int(item["item_id"]))

        if product is None:

            st.error(
                "A selected item is no longer available. "
                "Please cancel this order and select again."
            )

            st.stop()

        price = float(product["Price"])
        line_total = price * item["quantity"]

        order_total += line_total

        st.write(
            f"**{product['Item_Name']}** — "
            f"{item['quantity']} × Rs. {price:.2f} "
            f"= Rs. {line_total:.2f}"
        )

    st.markdown(
        f"**Order subtotal: Rs. {order_total:.2f}**"
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Confirm Order",
            use_container_width=True,
        ):

            try:

                order = confirm_order()

                st.success(
                    f"Order confirmed: {order['Order_ID']}"
                )

                st.rerun()

            except Exception as error:

                st.error(str(error))

    with col2:

        if st.button(
            "Cancel Order",
            use_container_width=True,
        ):

            cancel_order()

            st.warning("Your order has been cancelled.")

            st.rerun()


# ==========================================
# BILL GENERATION
# ==========================================

completed_order = st.session_state.completed_order

if completed_order:

    st.divider()

    st.subheader("Your Bill")

    st.write(
        f"**Order ID:** {completed_order['Order_ID']}"
    )

    st.write(
        f"**Customer:** {completed_order['Customer_Name']}"
    )

    st.write(
        f"**Subtotal:** Rs. "
        f"{completed_order['Subtotal']:.2f}"
    )

    st.markdown("### Delivery Details")

    distance_km = st.number_input(
        "Delivery Distance (kilometres)",
        min_value=0.0,
        value=0.0,
        step=0.5,
        key="delivery_distance_km",
    )

    delivery_charge = distance_km * DELIVERY_RATE_PER_KM

    st.caption(
        f"Delivery rate: Rs. {DELIVERY_RATE_PER_KM:.2f} per km"
    )

    st.write(
        f"**Delivery Charge:** Rs. {delivery_charge:.2f}"
    )

    payment_method = st.selectbox(
        "Payment Method",
        ["Cash", "Card", "Online"],
    )

    if st.button(
        "Generate Bill and Receipt",
        use_container_width=True,
    ):

        try:

            bill, receipt_path = create_order_bill(
                discount=0.0,
                tax_rate=5.0,
                payment_method=payment_method,
                distance_km=distance_km,
            )

            st.success("Your bill has been generated.")

            st.write(
                f"**Delivery Distance:** "
                f"{bill['Delivery_Distance_KM']:.2f} km"
            )

            st.write(
                f"**Delivery Charge:** "
                f"Rs. {bill['Delivery_Charge']:.2f}"
            )

            st.write(
                f"**Grand Total:** "
                f"Rs. {bill['Grand_Total']:.2f}"
            )

            with open(receipt_path, "rb") as receipt_file:

                st.download_button(
                    "Download PDF Receipt",
                    data=receipt_file,
                    file_name=f"{bill['Bill_ID']}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )

        except Exception as error:

            st.error(f"Billing error: {error}")


# ==========================================
# CHAT HISTORY
# ==========================================

st.divider()

st.subheader("Chat with RestaurantAI")

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================
# CHAT COMPOSER AND VOICE INPUT
# ==========================================

def submit_chat_message():

    message = st.session_state.get("chat_message", "").strip()

    if message:
        st.session_state.pending_typed_message = message

    st.session_state.chat_message = ""


col1, col2, col3 = st.columns(
    [10, 0.85, 0.9],
    vertical_alignment="bottom",
)

with col1:

    st.text_input(
        "Message",
        placeholder="Ask about our menu or place an order...",
        label_visibility="collapsed",
        key="chat_message",
    )

with col2:

    audio = st.audio_input(
        "Record voice message",
        label_visibility="collapsed",
        key="customer_voice",
    )

with col3:

    st.button(
        "➤",
        help="Send message",
        use_container_width=True,
        on_click=submit_chat_message,
    )


user_prompt = st.session_state.pop(
    "pending_typed_message",
    None,
)

voice_request = False


# ==========================================
# PROCESS RECORDED AUDIO
# ==========================================

if audio is not None:

    audio_bytes = audio.getvalue()

    audio_id = hashlib.sha256(audio_bytes).hexdigest()

    if audio_id != st.session_state.get("last_audio_id"):

        st.session_state.last_audio_id = audio_id

        st.caption("Voice message received · Transcribing…")
        voice_text = transcribe_audio(audio_bytes)

        if voice_text and not voice_text.startswith(
            ("Sorry,", "Speech recognition", "Voice input error")
        ):

            user_prompt = voice_text
            voice_request = True

        else:

            st.warning(voice_text)


# ==========================================
# AI RESPONSE
# ==========================================

if user_prompt:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_prompt,
        }
    )

    with st.chat_message("user"):

        st.markdown(user_prompt)

    with st.chat_message("assistant"):

        with st.spinner("RestaurantAI is preparing a response..."):

            try:

                result = get_ai_response(
                    messages=st.session_state.messages,
                    restaurant_data=restaurant_context,
                    selected_provider=selected_provider,
                )

                answer = result["response"]

                st.markdown(answer)

                st.caption(
                    f"AI Provider: {result['provider']}"
                )

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                    }
                )

                # Speak the response when voice input was used.

                if voice_request:

                    speech_text = json.dumps(answer)

                    components.html(
                        f"""
                        <script>
                        const message = {speech_text};

                        if ("speechSynthesis" in window) {{

                            window.speechSynthesis.cancel();

                            const speech =
                                new SpeechSynthesisUtterance(message);

                            speech.lang = "en-US";
                            speech.rate = 1;

                            window.speechSynthesis.speak(speech);
                        }}
                        </script>
                        """,
                        height=1,
                    )

            except Exception as error:

                st.error(f"AI error: {error}")
