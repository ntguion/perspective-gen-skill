#!/usr/bin/env python3
"""
Pre-flight spend limit checker
Claude MUST run this before every Agent Council session
"""

import sys
import yaml
from pathlib import Path

# Add core to path
skill_dir = Path(__file__).parent.parent
sys.path.insert(0, str(skill_dir))

from core.cost_tracking import estimate_question_cost, format_cost


def load_limits() -> dict:
    """Load spend limits from config"""
    limits_file = skill_dir / "config" / "limits.yaml"

    if not limits_file.exists():
        print("❌ Spend limits file not found")
        print(f"   Expected at: {limits_file}")
        print("   Run installation: python scripts/install.py")
        sys.exit(1)

    try:
        with open(limits_file, 'r') as f:
            config = yaml.safe_load(f)
        return config.get("spend_limit", {})
    except Exception as e:
        print(f"❌ Failed to load spend limits: {e}")
        sys.exit(1)


def check_limits(question: str, model: str = "gpt-5.1", verbose: bool = True) -> bool:
    """
    Check if running a session would exceed spend limits

    Returns:
        True if OK to proceed, False if limit would be exceeded
    """
    limits = load_limits()

    if not limits.get("enabled", True):
        if verbose:
            print("ℹ️  Spend limits disabled")
        return True

    # Estimate cost
    estimated_cost = estimate_question_cost(question, model=model)

    # Add 50% safety buffer
    estimated_with_buffer = estimated_cost * 1.5

    # Check limits
    max_per_session = limits.get("max_per_session", 2.00)
    max_total = limits.get("max_total", 50.00)
    current_total = limits.get("current_total", 0.00)

    available = max_total - current_total

    # Check per-session limit
    if estimated_with_buffer > max_per_session:
        if verbose:
            print("❌ LIMIT EXCEEDED - Per-Session")
            print(f"   Estimated cost: {format_cost(estimated_with_buffer)} (with 50% buffer)")
            print(f"   Per-session limit: {format_cost(max_per_session)}")
            print()
            print(f"   To proceed, increase max_per_session in:")
            print(f"   {skill_dir / 'config' / 'limits.yaml'}")
        return False

    # Check total budget
    if estimated_with_buffer > available:
        if verbose:
            print("❌ BUDGET EXCEEDED - Lifetime Total")
            print(f"   Estimated cost: {format_cost(estimated_with_buffer)} (with 50% buffer)")
            print(f"   Available budget: {format_cost(available)}")
            print(f"   Total used: {format_cost(current_total)} / {format_cost(max_total)}")
            print(f"   Sessions run: {limits.get('sessions_run', 0)}")
            print()
            print(f"   To reset budget, edit current_total in:")
            print(f"   {skill_dir / 'config' / 'limits.yaml'}")
        return False

    # All good!
    if verbose:
        print("✅ OK to proceed")
        print(f"   Model: {model}")
        print(f"   Estimated cost: {format_cost(estimated_cost)} (buffer: {format_cost(estimated_with_buffer)})")
        print(f"   Available budget: {format_cost(available)}")
        print(f"   Remaining after: {format_cost(available - estimated_with_buffer)}")

    return True


def update_spend(actual_cost: float):
    """Update spend tracking after a session completes"""
    limits_file = skill_dir / "config" / "limits.yaml"

    try:
        with open(limits_file, 'r') as f:
            config = yaml.safe_load(f)

        config["spend_limit"]["current_total"] += actual_cost
        config["spend_limit"]["sessions_run"] += 1

        with open(limits_file, 'w') as f:
            yaml.safe_dump(config, f, default_flow_style=False, sort_keys=False)

    except Exception as e:
        print(f"⚠️  Warning: Failed to update spend tracking: {e}")


def validate_config():
    """Validate that the skill is properly configured"""
    print("🔍 Validating Agent Council configuration...\n")

    # Check credentials
    creds_file = Path.home() / ".config" / "agent-council" / "credentials.yaml"
    if not creds_file.exists():
        print("❌ Credentials not found")
        print(f"   Expected at: {creds_file}")
        print("   Run: python scripts/install.py")
        return False
    print(f"✅ Credentials found at {creds_file}")

    # Check limits
    limits_file = skill_dir / "config" / "limits.yaml"
    if not limits_file.exists():
        print("❌ Spend limits not configured")
        print(f"   Expected at: {limits_file}")
        print("   Run: python scripts/install.py")
        return False
    print(f"✅ Spend limits configured at {limits_file}")

    # Check dependencies
    try:
        import openai
        import rich
        import yaml
        from agents import Agent
        print("✅ All dependencies installed")
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("   Run: python scripts/install.py")
        return False

    # Check core modules
    try:
        from core.credentials import load_credentials
        from core.agent_builder import AgentBuilder
        print("✅ Core modules loadable")
    except ImportError as e:
        print(f"❌ Core module error: {e}")
        return False

    print("\n✅ Configuration valid!")
    return True


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Agent Council spend limit checker")
    parser.add_argument("--estimate", help="Estimate cost for a question")
    parser.add_argument("--model", default="gpt-5.1", choices=["gpt-5", "gpt-5.1", "gpt-5.2"],
                        help="GPT model to use for cost estimation (default: gpt-5.1)")
    parser.add_argument("--validate", action="store_true", help="Validate configuration")
    args = parser.parse_args()

    if args.validate:
        if not validate_config():
            sys.exit(1)
        sys.exit(0)

    if args.estimate:
        if not check_limits(args.estimate, model=args.model):
            sys.exit(1)
        sys.exit(0)

    parser.print_help()


if __name__ == "__main__":
    main()
