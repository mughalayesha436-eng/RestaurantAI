
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from config import HF_MODEL_ID

_tokenizer = None
_model = None


def load_huggingface_model():
    """Load the local Hugging Face model once."""

    global _tokenizer, _model

    if _model is None:
        print("Loading local Hugging Face model...")

        _tokenizer = AutoTokenizer.from_pretrained(HF_MODEL_ID)

        _model = AutoModelForCausalLM.from_pretrained(
            HF_MODEL_ID,
            dtype=torch.float32
        )

        _model.eval()

        print("Hugging Face model loaded successfully.")

    return _tokenizer, _model


def get_huggingface_response(messages, restaurant_data=""):
    """Generate a response using the local model."""

    tokenizer, model = load_huggingface_model()

    system_message = f"""
You are RestaurantAI, a restaurant management assistant.

Answer using the restaurant information provided below.
Never invent prices, orders, or inventory quantities.

Restaurant information:
{restaurant_data}
"""

    conversation = [
        {
            "role": "system",
            "content": system_message
        }
    ]

    for message in messages:
        role = message.get("role")
        content = message.get("content", "")

        if role in ("user", "assistant") and content:
            conversation.append({
                "role": role,
                "content": content
            })

    prompt = tokenizer.apply_chat_template(
        conversation,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = tokenizer(
        prompt,
        return_tensors="pt"
    )

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=256,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id
        )

    new_tokens = outputs[0][inputs["input_ids"].shape[1]:]

    response = tokenizer.decode(
        new_tokens,
        skip_special_tokens=True
    )

    return response.strip()
