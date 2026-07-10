#!/usr/bin/env python3
"""Enforce and update local spend limits for Agent Council sessions."""

import argparse
import sys
from pathlib import Path

import yaml

skill_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(skill_dir))

from core.cost_tracking import (  # noqa: E402
    DEFAULT_MODEL,
    SUPPORTED_MODELS,
    estimate_question_cost,
    format_cost,
)


class SpendConfigurationError(RuntimeError):
    """Raised when the local spend-limit file is missing or invalid."""


def default_limits_file() -> Path:
    """Return the user-specific spend-limit path for this checkout."""
    return skill_dir / "config" / "limits.yaml"


def load_limits(limits_file: Path | None = None) -> tuple[Path, dict]:
    """Load and validate the spend-limit mapping."""
    path = limits_file or default_limits_file()
    if not path.exists():
        raise SpendConfigurationError(
            f"Spend limits file not found at {path}. Run: python scripts/install.py"
        )

    try:
        config = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise SpendConfigurationError(f"Failed to load spend limits: {exc}") from exc

    if not isinstance(config, dict) or not isinstance(config.get("spend_limit"), dict):
        raise SpendConfigurationError("Spend limits file must contain a spend_limit mapping")

    spend_limit = config["spend_limit"]
    for field in ("max_per_session", "max_total", "current_total"):
        try:
            spend_limit[field] = float(spend_limit.get(field, 0.0))
        except (TypeError, ValueError) as exc:
            raise SpendConfigurationError(f"Spend limit {field!r} must be numeric") from exc

    return path, config


def check_limits(
    question: str,
    model: str = DEFAULT_MODEL,
    *,
    context_chars: int = 0,
    verbose: bool = True,
    limits_file: Path | None = None,
) -> bool:
    """Return whether a buffered estimate fits both configured spend limits."""
    _, config = load_limits(limits_file)
    limits = config["spend_limit"]

    if not limits.get("enabled", True):
        if verbose:
            print("Spend limits disabled")
        return True

    estimated_cost = estimate_question_cost(
        question,
        model=model,
        context_chars=context_chars,
    )
    estimated_with_buffer = estimated_cost * 1.5
    max_per_session = limits["max_per_session"]
    max_total = limits["max_total"]
    current_total = limits["current_total"]
    available = max_total - current_total

    if estimated_with_buffer > max_per_session:
        if verbose:
            print("LIMIT EXCEEDED - Per-Session")
            print(f"Estimated cost: {format_cost(estimated_with_buffer)} (with 50% buffer)")
            print(f"Per-session limit: {format_cost(max_per_session)}")
        return False

    if estimated_with_buffer > available:
        if verbose:
            print("BUDGET EXCEEDED - Lifetime Total")
            print(f"Estimated cost: {format_cost(estimated_with_buffer)} (with 50% buffer)")
            print(f"Available budget: {format_cost(available)}")
            print(f"Total used: {format_cost(current_total)} / {format_cost(max_total)}")
        return False

    if verbose:
        print("OK to proceed")
        print(f"Model: {model}")
        print(f"Estimated cost: {format_cost(estimated_cost)}")
        print(f"Buffered estimate: {format_cost(estimated_with_buffer)}")
        print(f"Available budget: {format_cost(available)}")

    return True


def update_spend(actual_cost: float, limits_file: Path | None = None) -> None:
    """Atomically add a completed session's reported cost to local tracking."""
    if actual_cost < 0:
        raise ValueError("Actual cost cannot be negative")

    path, config = load_limits(limits_file)
    limits = config["spend_limit"]
    limits["current_total"] += actual_cost
    limits["sessions_run"] = int(limits.get("sessions_run", 0)) + 1

    temp_path = path.with_suffix(f"{path.suffix}.tmp")
    temp_path.write_text(
        yaml.safe_dump(config, default_flow_style=False, sort_keys=False),
        encoding="utf-8",
    )
    temp_path.replace(path)


def validate_config() -> bool:
    """Validate paths and imports without reading the credential value."""
    print("Validating Agent Council configuration...\n")
    valid = True

    credentials_file = Path.home() / ".config" / "agent-council" / "credentials.yaml"
    if credentials_file.exists():
        print(f"Credentials file present at {credentials_file}")
    else:
        print(f"Credentials file missing at {credentials_file}")
        valid = False

    try:
        path, _ = load_limits()
        print(f"Spend limits configured at {path}")
    except SpendConfigurationError as exc:
        print(exc)
        valid = False

    try:
        import agents  # noqa: F401
        import rich  # noqa: F401

        from core.agent_builder import AgentBuilder  # noqa: F401
    except ImportError as exc:
        print(f"Dependency or core import failed: {exc}")
        valid = False
    else:
        print("Dependencies and core modules import successfully")

    return valid


def build_parser() -> argparse.ArgumentParser:
    """Build the spend-check CLI parser."""
    parser = argparse.ArgumentParser(description="Agent Council spend limit checker")
    parser.add_argument("--estimate", help="Estimate cost for a question")
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        choices=SUPPORTED_MODELS,
        help=f"Model used for estimation (default: {DEFAULT_MODEL})",
    )
    parser.add_argument("--validate", action="store_true", help="Validate configuration")
    return parser


def main() -> int:
    """Run the CLI and return a process exit code."""
    args = build_parser().parse_args()
    try:
        if args.validate:
            return 0 if validate_config() else 1
        if args.estimate:
            return 0 if check_limits(args.estimate, model=args.model) else 1
    except SpendConfigurationError as exc:
        print(f"Configuration error: {exc}")
        return 1

    build_parser().print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
