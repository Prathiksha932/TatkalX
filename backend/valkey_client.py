import os
import valkey
from dotenv import load_dotenv

load_dotenv()

valkey_client = valkey.from_url(
    os.getenv("VALKEY_URL"),
    decode_responses=True
)