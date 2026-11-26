import os
from pathlib import Path
from dotenv import load_dotenv

# Find the project's root directory.
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables from the .env file.
load_dotenv(BASE_DIR / ".env")

# Groq configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Qdrant configuration
QDRANT_URL = os.getenv(
    "QDRANT_URL",
    "http://localhost:6333"
)
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

QDRANT_COLLECTION = os.getenv(
    "QDRANT_COLLECTION",
    "scalable_rag_documents"
)

# Embedding model configuration
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)

# Valkey configuration
VALKEY_URL = os.getenv(
    "VALKEY_URL",
    "redis://localhost:6379/0"
)

# Document upload directory
UPLOAD_DIR = BASE_DIR / "data" / "uploads"

# Create upload directory if it doesn't exist.
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

print("Application configuration loaded successfully!")