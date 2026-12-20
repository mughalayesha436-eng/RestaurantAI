
from google import genai
from config import GEMINI_API_KEY, GEMINI_MODEL


def get_gemini_response(messages, restaurant_data=""):
    """Generate a restaurant-aware response using Gemini."""

    if not GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing from .env.")

    client = genai.Client(api_key=GEMINI_API_KEY)

    system_instruction = f"""
You are RestaurantAI, a helpful restaurant management assistant.

Answer questions using the restaurant information below.
Never invent prices, orders, inventory quantities, or bill details.

Do not claim that an order or spreadsheet has been updated
unless the application confirms that the operation was completed.

Restaurant information:
{restaurant_data}
"""

    conversation = []

    for message in messages:
        role = message.get("role")
        content = message.get("content", "")

        if role in ("user", "assistant") and content:
            conversation.append({
                "role": role,
                "parts": [{"text": content}]
            })

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=conversation,
        config={
            "system_instruction": system_instruction,
            "temperature": 0.3,
            "max_output_tokens": 1024
        }
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text.strip()
