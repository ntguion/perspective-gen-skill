#!/usr/bin/env python3
"""Install Agent Council dependencies and create local configuration safely."""

import os
import subprocess
import sys
from datetime import date
from getpass import getpass
from pathlib import Path

MINIMUM_PYTHON = (3, 11)


def create_credentials_file(path: Path, api_key: str) -> None:
    """Create a new credentials file without a world-readable permission window."""
    import yaml

    payload = yaml.safe_dump({"openai": {"api_key": api_key}}, sort_keys=False)
    if os.name == "nt":
        with path.open("x", encoding="utf-8") as credentials:
            credentials.write(payload)
        return

    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as credentials:
        credentials.write(payload)


def install_dependencies(skill_dir: Path) -> None:
    """Install the reviewed dependency ranges from requirements.txt."""
    requirements = skill_dir / "requirements.txt"
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", str(requirements)],
        check=True,
    )


def main() -> int:
    """Run the interactive installer."""
    print("Agent Council Skill - Installation")
    print("=" * 60)

    if sys.version_info < MINIMUM_PYTHON:
        required = ".".join(map(str, MINIMUM_PYTHON))
        current = f"{sys.version_info.major}.{sys.version_info.minor}"
        print(f"Python {required}+ required; current interpreter is {current}")
        return 1

    skill_dir = Path(__file__).resolve().parent.parent
    print("Installing dependencies...")
    try:
        install_dependencies(skill_dir)
    except subprocess.CalledProcessError as exc:
        print(f"Dependency installation failed with exit code {exc.returncode}")
        return 1

    config_dir = Path.home() / ".config" / "agent-council"
    config_dir.mkdir(parents=True, exist_ok=True)
    if os.name != "nt":
        os.chmod(config_dir, 0o700)
    credentials_file = config_dir / "credentials.yaml"

    if not credentials_file.exists():
        print(f"\nThe API key will be stored at {credentials_file}")
        print("This file is outside the repository and restricted to your user account on Unix.")
        api_key = getpass("Enter OpenAI API key (input hidden): ").strip()
        if not api_key:
            print("API key cannot be empty")
            return 1

        print("Validating API key...")
        try:
            import openai

            openai.OpenAI(api_key=api_key).models.list()
        except Exception as exc:
            print(f"API key validation failed: {exc}")
            return 1

        try:
            create_credentials_file(credentials_file, api_key)
        except FileExistsError:
            print("Credentials file appeared during setup; leaving it unchanged")
            return 1
        print("Credentials saved")
    else:
        print(f"\nCredentials already configured at {credentials_file}")

    limits_file = skill_dir / "config" / "limits.yaml"
    if not limits_file.exists():
        import yaml

        print("\nSpend limits protect against unexpected API costs.")
        enable_limits = input("Enable spend limits? (Y/n): ").strip().lower() not in {"n", "no"}
        if enable_limits:
            try:
                per_session_input = input("Max cost per session (default $2.00): ")
                total_budget_input = input("Max lifetime budget (default $50.00): ")
                per_session = float(per_session_input.strip() or "2.00")
                total_budget = float(total_budget_input.strip() or "50.00")
            except ValueError:
                print("Spend limits must be numeric")
                return 1
            if per_session <= 0 or total_budget <= 0 or total_budget < per_session:
                print("Limits must be positive and total budget must cover one session")
                return 1
        else:
            per_session = total_budget = 0.0

        limits_config = {
            "spend_limit": {
                "enabled": enable_limits,
                "max_per_session": per_session,
                "max_total": total_budget,
                "current_total": 0.0,
                "sessions_run": 0,
                "last_reset": str(date.today()),
            }
        }
        limits_file.write_text(
            yaml.safe_dump(limits_config, default_flow_style=False, sort_keys=False),
            encoding="utf-8",
        )
        print("Spend limits configured")
    else:
        print("\nSpend limits already configured")

    try:
        sys.path.insert(0, str(skill_dir))
        from core.agent_builder import AgentBuilder
        from core.credentials import load_credentials

        credentials = load_credentials()
        AgentBuilder.initialize(credentials["openai_api_key"])
    except Exception as exc:
        print(f"Installation validation failed: {exc}")
        return 1

    print("\nInstallation complete")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
