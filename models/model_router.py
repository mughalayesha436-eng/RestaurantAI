
from services.groq_service import get_groq_response
from services.gemini_service import get_gemini_response
from services.huggingface_service import get_huggingface_response


PROVIDERS = {
    "Groq": get_groq_response,
    "Gemini": get_gemini_response,
    "Hugging Face (Local)": get_huggingface_response
}


def get_ai_response(
    messages,
    restaurant_data="",
    selected_provider="Automatic"
):
    """
    Generate an AI response using automatic fallback
    or a manually selected provider.
    """

    if selected_provider == "Automatic":
        provider_order = [
            "Groq",
            "Gemini",
            "Hugging Face (Local)"
        ]

    else:
        if selected_provider not in PROVIDERS:
            raise ValueError("Invalid AI provider selected.")

        provider_order = [selected_provider]

    errors = []

    for provider_name in provider_order:

        try:
            response = PROVIDERS[provider_name](
                messages,
                restaurant_data
            )

            if response and response.strip():
                return {
                    "provider": provider_name,
                    "response": response
                }

            errors.append(
                f"{provider_name}: Empty response"
            )

        except Exception as error:
            errors.append(
                f"{provider_name}: {str(error)}"
            )

    raise RuntimeError(
        "All selected AI providers failed:\n"
        + "\n".join(errors)
    )
