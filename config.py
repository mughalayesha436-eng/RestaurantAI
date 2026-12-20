
import os
from pathlib import Path
from dotenv import load_dotenv

# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# GROQ AI
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "openai/gpt-oss-20b"

# GEMINI AI
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = "gemini-3.5-flash"

# HUGGING FACE LOCAL AI
HF_MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"

# GOOGLE SHEETS
GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
GOOGLE_CREDENTIALS_FILE = str(
    BASE_DIR / "credentials.json"
)
DELIVERY_RATE_PER_KM = 30