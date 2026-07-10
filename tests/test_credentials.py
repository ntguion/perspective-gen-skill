import os
import stat
from pathlib import Path

import yaml

from scripts.install import create_credentials_file


def test_credentials_file_is_created_exclusively(tmp_path: Path) -> None:
    credentials_file = tmp_path / "credentials.yaml"
    create_credentials_file(credentials_file, "placeholder")

    assert yaml.safe_load(credentials_file.read_text(encoding="utf-8")) == {
        "openai": {"api_key": "placeholder"}
    }
    if os.name != "nt":
        assert stat.S_IMODE(credentials_file.stat().st_mode) == 0o600


def test_credentials_file_is_never_overwritten(tmp_path: Path) -> None:
    credentials_file = tmp_path / "credentials.yaml"
    credentials_file.write_text("existing", encoding="utf-8")

    try:
        create_credentials_file(credentials_file, "placeholder")
    except FileExistsError:
        pass
    else:
        raise AssertionError("existing credentials file was overwritten")

    assert credentials_file.read_text(encoding="utf-8") == "existing"
