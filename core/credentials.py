"""
Credentials management - loads API key from secure location
"""

import os
import yaml
from pathlib import Path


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
        with open(creds_path, 'r') as f:
            creds = yaml.safe_load(f)

        api_key = creds.get('openai', {}).get('api_key')
        if not api_key:
            raise ValueError("OpenAI API key not found in credentials file")

        return {
            'openai_api_key': api_key,
            'organization_id': creds.get('openai', {}).get('organization_id')
        }

    except Exception as e:
        raise RuntimeError(f"Failed to load credentials: {e}")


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
