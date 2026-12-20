
from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL


def get_groq_response(messages, restaurant_data=""):
    """Generate a restaurant-aware response using Groq."""

    if not GROQ_API_KEY:
        raise ValueError("Groq API key is missing from .env.")

    client = Groq(api_key=GROQ_API_KEY)

    system_message = f"""
You are RestaurantAI, a helpful restaurant management assistant.

Answer questions using the restaurant information provided below.
Do not invent menu prices, orders, inventory quantities, or bill details.

If information is missing, clearly tell the user.
Do not claim that an order or spreadsheet has been updated unless
the application confirms that the operation was completed.

Restaurant information:
{restaurant_data}
"""

    conversation = [
        {"role": "system", "content": system_message}
    ]

    for message in messages:
        role = message.get("role")
        content = message.get("content", "")

        if role in ("user", "assistant") and content:
            conversation.append({
                "role": role,
                "content": content
            })

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=conversation,
        temperature=0.3,
        max_tokens=1024
    )

    return response.choices[0].message.content.strip()
