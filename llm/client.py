
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


ROOT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(ROOT_DIR / ".env")


class LLMClient:
    def __init__(self):
        self.model = os.getenv("OPENAI_MODEL", "gpt-6-luna")
        self.client = OpenAI(
            timeout=15.0,
            max_retries=1
        )

    def generate(self, instructions, user_input, max_tokens=512):
        response = self.client.responses.create(
            model=self.model,
            instructions=instructions,
            input=user_input,
            max_output_tokens=max_tokens,
            store=False
        )

        if response.status != "completed":
            raise RuntimeError("LLM response incomplete")

        if not response.output_text.strip():
            raise RuntimeError("LLM returned an empty response")

        return response.output_text.strip()
