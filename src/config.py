import os
from dotenv import load_dotenv

load_dotenv()

AZURE_STORAGE_CONNECTION_STRING = os.getenv("AZURE_STORAGE_CONNECTION_STRING", "")
AZURE_STORAGE_CONTAINER_INPUT = os.getenv("AZURE_STORAGE_CONTAINER_INPUT", "video-input")
AZURE_STORAGE_CONTAINER_OUTPUT = os.getenv("AZURE_STORAGE_CONTAINER_OUTPUT", "video-output")
AZURE_KEYVAULT_URL = os.getenv("AZURE_KEYVAULT_URL", "")

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

MAX_VIDEO_SIZE_MB = int(os.getenv("MAX_VIDEO_SIZE_MB", "500"))
OUTPUT_QUALITY = os.getenv("OUTPUT_QUALITY", "high")
DEFAULT_FPS = int(os.getenv("DEFAULT_FPS", "30"))
APP_PORT = int(os.getenv("APP_PORT", "8000"))

INPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "input")
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
TEMP_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "temp")
