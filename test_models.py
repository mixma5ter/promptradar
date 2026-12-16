# test_models.py
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.environ["OPENAI_API_KEY"],
    base_url=os.environ["OPENAI_BASE_URL"],
)
for m in client.models.list():
    mid = m.id
    if any(s in mid.lower() for s in ("sonar", "search")):
        print(mid)
