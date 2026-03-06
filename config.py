import os
from pathlib import Path

BASE_DIR       = Path(__file__).parent
PDF_DIR        = BASE_DIR / "data" / "pdfs"
STORAGE_DIR    = BASE_DIR / "data" / "storage"
IMAGES_DIR     = BASE_DIR / "data" / "extracted_images"  # saved per doc pipeline step 2

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL      = "gpt-4o"
EMBED_MODEL    = "text-embedding-3-small"
TOP_K          = 6
TEMPERATURE    = 0.2
MAX_TOKENS     = 1500
