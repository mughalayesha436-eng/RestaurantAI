import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv


# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Load local environment variables
load_dotenv(BASE_DIR / ".env")


def get_setting(name, default=None):
    """Read a setting from Streamlit Secrets or local .env."""
    try:
        value = st.secrets[name]
        if value is not None:
            return value
    except Exception:
        pass

    return os.getenv(name, default)


# GROQ AI
GROQ_API_KEY = get_setting("GROQ_API_KEY")
GROQ_MODEL = "openai/gpt-oss-20b"

# GEMINI AI
GEMINI_API_KEY = get_setting("GEMINI_API_KEY")
GEMINI_MODEL = "gemini-3.5-flash"

# HUGGING FACE LOCAL AI
HF_MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"

# GOOGLE SHEETS
GOOGLE_SHEET_ID = get_setting("GOOGLE_SHEET_ID")
GOOGLE_CREDENTIALS_FILE = str(
    BASE_DIR / "credentials.json"
)

# DELIVERY
DELIVERY_RATE_PER_KM = 30