from pathlib import Path

import pytest


def test_fetch_file_info(tmp_path: Path) -> None:
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("hello world", encoding="utf-8")

    stat = sample_file.stat()
    assert sample_file.exists()
    assert sample_file.name == "sample.txt"
    assert stat.st_size == len("hello world")
    assert sample_file.read_text(encoding="utf-8") == "hello world"


def test_missing_file_raises(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.txt"
    assert not missing.exists()
    with pytest.raises(FileNotFoundError):
        missing.read_text(encoding="utf-8")


def test_reading_directory_as_file_raises(tmp_path: Path) -> None:
    folder = tmp_path / "subfolder"
    folder.mkdir()
    with pytest.raises(IsADirectoryError):
        folder.read_text(encoding="utf-8")


def test_invalid_utf8_bytes_raises(tmp_path: Path) -> None:
    binary_file = tmp_path / "corrupt.bin"
    binary_file.write_bytes(b"\xff\xfe\x00\x80")
    with pytest.raises(UnicodeDecodeError):
        binary_file.read_text(encoding="utf-8")
