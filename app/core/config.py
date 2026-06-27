import os

BRAIN_URL = os.getenv("BRAIN_URL", "https://brain.kimuserver.com")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")

NEXTCLOUD_CONTAINER = os.getenv("NEXTCLOUD_CONTAINER", "nextcloud_app")
NEXTCLOUD_SCAN_PATH = os.getenv("NEXTCLOUD_SCAN_PATH", "Jackyyy/files/Brain")

MAX_AGENT_STEPS = int(os.getenv("MAX_AGENT_STEPS", "6"))
