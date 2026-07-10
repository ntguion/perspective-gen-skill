"""
Credentials management - loads API key from secure location
"""

from pathlib import Path

import yaml


def load_credentials() -> dict:
    """
    Load OpenAI credentials from ~/.config/agent-council/credentials.yaml

    This file is OUTSIDE the skill directory and should NEVER be read by Claude.
    Only this module accesses it.
    """
    creds_path = Path.home() / ".config" / "agent-council" / "credentials.yaml"

    if not creds_path.exists():
        raise FileNotFoundError(
            f"Credentials file not found at {creds_path}\n"
            "Please run the installation script first:\n"
            "  python scripts/install.py"
        )

    try:
        with open(creds_path, encoding="utf-8") as f:
            creds = yaml.safe_load(f)

        if not isinstance(creds, dict):
            raise ValueError("Credentials file must contain a YAML mapping")

        openai_config = creds.get("openai", {})
        if not isinstance(openai_config, dict):
            raise ValueError("The 'openai' credentials entry must be a YAML mapping")

        api_key = openai_config.get("api_key")
        if not api_key:
            raise ValueError("OpenAI API key not found in credentials file")

        return {
            "openai_api_key": api_key,
            "organization_id": openai_config.get("organization_id"),
        }

    except Exception as exc:
        raise RuntimeError(f"Failed to load credentials: {exc}") from exc


def validate_api_key(api_key: str) -> bool:
    """
    Validate OpenAI API key by making a test call
    """
    try:
        import openai

        client = openai.OpenAI(api_key=api_key)
        # Quick test call
        client.models.list()
        return True
    except Exception as e:
        print(f"API key validation failed: {e}")
        return False
