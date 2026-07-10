from pathlib import Path

import pytest
import yaml

from scripts.check_spend import check_limits, load_limits, update_spend


def write_limits(path: Path, **overrides) -> None:
    values = {
        "enabled": True,
        "max_per_session": 2.0,
        "max_total": 50.0,
        "current_total": 0.0,
        "sessions_run": 0,
    }
    values.update(overrides)
    path.write_text(yaml.safe_dump({"spend_limit": values}), encoding="utf-8")


def test_limit_check_passes_and_blocks(tmp_path: Path) -> None:
    limits_file = tmp_path / "limits.yaml"
    write_limits(limits_file)
    assert check_limits("short question", verbose=False, limits_file=limits_file)

    write_limits(limits_file, max_per_session=0.01)
    assert not check_limits("short question", verbose=False, limits_file=limits_file)


def test_limit_check_includes_context(tmp_path: Path) -> None:
    limits_file = tmp_path / "limits.yaml"
    write_limits(limits_file, max_per_session=0.90)

    assert check_limits("short question", verbose=False, limits_file=limits_file)
    assert not check_limits(
        "short question",
        context_chars=20_000,
        verbose=False,
        limits_file=limits_file,
    )


def test_update_spend_is_persisted(tmp_path: Path) -> None:
    limits_file = tmp_path / "limits.yaml"
    write_limits(limits_file)

    update_spend(0.75, limits_file)
    _, config = load_limits(limits_file)

    assert config["spend_limit"]["current_total"] == pytest.approx(0.75)
    assert config["spend_limit"]["sessions_run"] == 1


def test_negative_spend_is_rejected(tmp_path: Path) -> None:
    limits_file = tmp_path / "limits.yaml"
    write_limits(limits_file)

    with pytest.raises(ValueError, match="cannot be negative"):
        update_spend(-0.01, limits_file)
