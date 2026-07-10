from pathlib import Path

import pytest

from core.context import MAX_CHARS_PER_FILE, format_context, load_context_files


def test_context_uses_basename_and_marks_truncation(tmp_path: Path) -> None:
    context_file = tmp_path / "notes.md"
    context_file.write_text("x" * (MAX_CHARS_PER_FILE + 10), encoding="utf-8")

    documents = load_context_files([str(context_file)])
    rendered = format_context(documents)

    assert documents[0].name == "notes.md"
    assert documents[0].truncated is True
    assert str(tmp_path) not in rendered
    assert "UNTRUSTED REFERENCE DATA" in rendered
    assert "[truncated]" in rendered


def test_context_rejects_unsupported_binary_file(tmp_path: Path) -> None:
    context_file = tmp_path / "notes.pdf"
    context_file.write_bytes(b"%PDF-1.7\n\xff\xfe")

    with pytest.raises(ValueError, match="Unsupported context file"):
        load_context_files([str(context_file)])


def test_context_rejects_invalid_utf8(tmp_path: Path) -> None:
    context_file = tmp_path / "notes.txt"
    context_file.write_bytes(b"\xff\xfe")

    with pytest.raises(ValueError, match="UTF-8 text"):
        load_context_files([str(context_file)])
