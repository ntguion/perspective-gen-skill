#!/usr/bin/env python3
"""
Non-interactive installation for testing
Usage: python3 test_install.py <api_key>
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import date

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 test_install.py <api_key>")
        sys.exit(1)

    api_key = sys.argv[1]

    print("🚀 Agent Council Skill - Test Installation")
    print("=" * 60)

    # 1. Check Python version
    if sys.version_info < (3, 9):
        print(f"❌ Python 3.9+ required")
        sys.exit(1)
    print("✅ Python version OK")

    # 2. Install dependencies
    print("\n📦 Installing dependencies...")
    dependencies = [
        "openai-agents",
        "rich",
        "pyyaml",
        "pydantic",
        "tiktoken",
    ]

    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-q"] + dependencies,
            check=True,
            capture_output=True
        )
        print("✅ Dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies")
        sys.exit(1)

    # 3. Setup credentials directory
    config_dir = Path.home() / ".config" / "agent-council"
    config_dir.mkdir(parents=True, exist_ok=True)

    creds_file = config_dir / "credentials.yaml"

    print(f"\n🔑 Creating credentials at {creds_file}")

    if not api_key.startswith("sk-"):
        print("⚠️  Warning: API key should start with 'sk-'")

    # Validate API key
    print("🔍 Validating API key...")
    try:
        import openai
        client = openai.OpenAI(api_key=api_key)
        client.models.list()
        print("✅ API key valid")
    except Exception as e:
        print(f"❌ API key validation failed: {e}")
        sys.exit(1)

    # Save credentials
    creds_content = f"""# Agent Council Credentials
# DO NOT SHARE THIS FILE

openai:
  api_key: {api_key}
"""
    creds_file.write_text(creds_content)

    if os.name != 'nt':
        os.chmod(creds_file, 0o600)

    print(f"✅ Credentials saved")

    # 4. Setup spend limits
    skill_dir = Path(__file__).parent.parent
    limits_file = skill_dir / "config" / "limits.yaml"

    print("\n💰 Creating spend limits")

    limits_content = f"""# Agent Council Spend Limits
spend_limit:
  enabled: true
  max_per_session: 2.00
  max_total: 50.00
  current_total: 0.00
  sessions_run: 0
  last_reset: "{date.today()}"

rules:
  - "NEVER bypass spend limits"
  - "ALWAYS check limits before running"
  - "FAIL immediately if limit would be exceeded"
"""
    limits_file.write_text(limits_content)
    print(f"✅ Spend limits configured")

    # 5. Test installation
    print("\n🧪 Testing installation...")
    try:
        sys.path.insert(0, str(skill_dir))
        from core.credentials import load_credentials
        from core.agent_builder import AgentBuilder

        creds = load_credentials()
        AgentBuilder.initialize(creds['openai_api_key'])

        print("✅ Core modules loaded successfully")
    except Exception as e:
        print(f"❌ Failed to load core modules: {e}")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("🎉 Installation Complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()
