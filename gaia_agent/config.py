import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Settings:
    base_url: str = os.getenv('MODEL_BASE_URL', 'http://127.0.0.1:8081/v1')
    model: str = os.getenv('MODEL_NAME', 'qwen3-4b-local')
    api_key: str = os.getenv('MODEL_API_KEY', 'local')
    timeout: int = int(os.getenv('MODEL_TIMEOUT', '180'))
    max_steps: int = int(os.getenv('MAX_STEPS', '12'))
    task_timeout: int = int(os.getenv('TASK_TIMEOUT', '600'))
    vision_model: str = os.getenv('VISION_MODEL', '')
    max_tokens: int = int(os.getenv('MAX_TOKENS', '512'))
