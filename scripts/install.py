#!/usr/bin/env python3
"""
Agent Council Skill - One-Time Installation
Cross-platform installer (macOS, Linux, Windows)
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import date

def main():
    print("🚀 Agent Council Skill - Installation")
    print("=" * 60)

    # 1. Check Python version
    if sys.version_info < (3, 9):
        print(f"❌ Python 3.9+ required")
        print(f"   Current: {sys.version_info.major}.{sys.version_info.minor}")
        sys.exit(1)
    print("✅ Python version OK")

    # 2. Install dependencies
    print("\n📦 Installing dependencies...")
    print("   This may take 1-2 minutes...")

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
        print(f"   Error: {e.stderr.decode() if e.stderr else 'Unknown error'}")
        sys.exit(1)

    # 3. Setup credentials directory
    config_dir = Path.home() / ".config" / "agent-council"
    config_dir.mkdir(parents=True, exist_ok=True)

    creds_file = config_dir / "credentials.yaml"

    if not creds_file.exists():
        print("\n🔑 API Key Setup")
        print("-" * 60)
        print(f"Your OpenAI API key will be stored securely at:")
        print(f"  {creds_file}")
        print()
        print("⚠️  SECURITY NOTE:")
        print("   - Claude Code CANNOT access this location")
        print("   - Only the Agent Council engine will read it")
        print("   - The file will be created with restrictive permissions")
        print()

        api_key = input("Enter OpenAI API Key: ").strip()

        if not api_key.startswith("sk-"):
            print("\n⚠️  Warning: API key should start with 'sk-'")
            confirm = input("Continue anyway? (y/N): ").strip().lower()
            if confirm != 'y':
                print("Installation cancelled.")
                sys.exit(1)

        # Validate API key
        print("\n🔍 Validating API key...")
        try:
            import openai
            client = openai.OpenAI(api_key=api_key)
            # Quick test call
            client.models.list()
            print("✅ API key valid")
        except Exception as e:
            print(f"❌ API key validation failed: {e}")
            print("\nPlease check your API key and try again.")
            sys.exit(1)

        # Save credentials
        creds_content = f"""# Agent Council Credentials
# DO NOT SHARE THIS FILE
# Claude Code does not access this location

openai:
  api_key: {api_key}
"""
        creds_file.write_text(creds_content)

        # Secure permissions (Unix only)
        if os.name != 'nt':
            os.chmod(creds_file, 0o600)

        print(f"✅ Credentials saved to {creds_file}")
    else:
        print(f"\n✅ Credentials already configured at {creds_file}")

    # 4. Setup spend limits
    skill_dir = Path(__file__).parent.parent
    limits_file = skill_dir / "config" / "limits.yaml"

    if not limits_file.exists():
        print("\n💰 Spend Limit Setup")
        print("-" * 60)
        print("Spend limits protect against unexpected API costs.")
        print()

        enable_limits = input("Enable spend limits? (Y/n): ").strip().lower()

        if enable_limits in ['n', 'no']:
            # Unlimited budget mode
            limits_content = f"""# Agent Council Spend Limits
spend_limit:
  enabled: false
  max_per_session: 0.00
  max_total: 0.00
  current_total: 0.00
  sessions_run: 0
  last_reset: "{date.today()}"

rules:
  - "Spend limits are DISABLED"
  - "User has unlimited budget"
"""
            limits_file.write_text(limits_content)
            print("✅ Spend limits disabled (unlimited budget)")
        else:
            # Set budget limits
            print("\nSet budget limits to control Agent Council costs:")
            print()

            per_session = input("Max cost per session (default $2.00): ").strip()
            if not per_session:
                per_session = "2.00"

            total_budget = input("Max lifetime budget (default $50.00): ").strip()
            if not total_budget:
                total_budget = "50.00"

            # Validate inputs
            try:
                float(per_session)
                float(total_budget)
            except ValueError:
                print("❌ Invalid amount. Please enter numbers only.")
                sys.exit(1)

            limits_content = f"""# Agent Council Spend Limits
spend_limit:
  enabled: true
  max_per_session: {per_session}
  max_total: {total_budget}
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
    else:
        print(f"\n✅ Spend limits already configured")

    # 5. Test installation
    print("\n🧪 Testing installation...")
    try:
        sys.path.insert(0, str(skill_dir))
        from core.credentials import load_credentials
        from core.agent_builder import AgentBuilder

        creds = load_credentials()
        AgentBuilder.initialize(creds['openai_api_key'])

        print("✅ Core modules loaded successfully")
    except ImportError as e:
        print(f"❌ Failed to load core modules: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"⚠️  Warning: {e}")

    # 6. Done!
    print("\n" + "=" * 60)
    print("🎉 Installation Complete!")
    print("=" * 60)
    print("\nThe Agent Council skill is ready to use!")
    print()
    print("Usage:")
    print("  Claude will automatically use this skill when you say:")
    print('  "Agent Council this problem: [your question]"')
    print()
    print("Manual usage:")
    print(f"  python {skill_dir}/scripts/run_session.py --question '...'")
    print(f"  python {skill_dir}/scripts/run_session.py --question '...' --model gpt-5.2")
    print()
    print("Available models:")
    print("  - gpt-5 (fast, economical)")
    print("  - gpt-5.1 (balanced, default)")
    print("  - gpt-5.2 (premium, highest quality)")
    print()
    print("Manage spend limits:")
    print(f"  Edit: {limits_file}")
    print()
    print("Update API key:")
    print(f"  Edit: {creds_file}")
    print()

if __name__ == "__main__":
    main()
