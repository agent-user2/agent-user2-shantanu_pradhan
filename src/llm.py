"""Small Azure OpenAI adapter; all credit decisions remain deterministic."""

from __future__ import annotations

import os

from dotenv import load_dotenv


def azure_configured() -> bool:
    """Return whether the minimum Azure OpenAI settings are present."""
    load_dotenv()
    endpoint = os.getenv("AZURE_AI_ENDPOINT", "").strip()
    key = os.getenv("AZURE_AI_KEY", "").strip()
    placeholder_keys = {"your_azure_key", "your-azure-openai-key", "replace_with_a_rotated_key"}
    return bool(endpoint and key and key.lower() not in placeholder_keys)


def generate_completion(system_prompt: str, user_prompt: str) -> str:
    """Generate text using the configured Azure OpenAI deployment."""
    load_dotenv()
    from openai import AzureOpenAI

    client = AzureOpenAI(
        azure_endpoint=os.environ["AZURE_AI_ENDPOINT"],
        api_key=os.environ["AZURE_AI_KEY"],
        api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview"),
    )
    response = client.chat.completions.create(
        model=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4.1-mini"),
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        max_tokens=500,
    )
    return response.choices[0].message.content or ""