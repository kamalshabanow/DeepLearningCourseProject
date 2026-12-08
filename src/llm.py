"""Shared LLM settings. The agent AND the baseline import this, so they always use the same model."""
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
TEMPERATURE = 0
client = OpenAI()  # reads OPENAI_API_KEY from .env

DATASET_DESCRIPTION = (
    "Baku Metro daily passenger trips by station in 2025 (27 stations), "
    "and the Azerbaijan production calendar of holidays and non-working days (2015-2026)"
)

# Both prompts tell the model to use this exact sentence when the data has no answer.
NO_ANSWER = "The data does not contain the answer."
