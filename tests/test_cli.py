# Copyright (c) 2026 lz21651028-pixel
"""Exercise real file input and safe output creation."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from csv2md.cli import app


def test_prints_table_without_changing_input(tmp_path: Path) -> None:
    source = tmp_path / "实验.csv"
    content = b"\xef\xbb\xbfcode,value\n001,ok\n"
    _ = source.write_bytes(content)

    result = CliRunner().invoke(app, [str(source)])

    assert result.exit_code == 0
    assert "001" in result.stdout
    assert source.read_bytes() == content


def test_writes_new_output(tmp_path: Path) -> None:
    source = tmp_path / "input.csv"
    target = tmp_path / "result.md"
    _ = source.write_text("name,value\nx,001\n", encoding="utf-8")

    result = CliRunner().invoke(app, [str(source), "-o", str(target)])

    assert result.exit_code == 0
    assert "001" in target.read_text(encoding="utf-8")
    assert result.stdout == ""


@pytest.mark.parametrize("same_path", [False, True])
def test_refuses_to_overwrite(tmp_path: Path, *, same_path: bool) -> None:
    source = tmp_path / "input.csv"
    target = source if same_path else tmp_path / "existing.md"
    _ = source.write_text("a,b\n1,2\n", encoding="utf-8")
    if not same_path:
        _ = target.write_text("keep me", encoding="utf-8")
    original = target.read_bytes()

    result = CliRunner().invoke(app, [str(source), "-o", str(target)])

    assert result.exit_code == 2
    assert target.read_bytes() == original
    assert "Error:" in result.stderr


@pytest.mark.parametrize("content", [b"", b"a,b\n1", b"\xff", b'a,b\n"oops'])
def test_bad_input_does_not_create_output(tmp_path: Path, content: bytes) -> None:
    source = tmp_path / "bad.csv"
    target = tmp_path / "result.md"
    _ = source.write_bytes(content)

    result = CliRunner().invoke(app, [str(source), "-o", str(target)])

    assert result.exit_code == 2
    assert not target.exists()
    assert "Error:" in result.stderr


def test_reports_missing_file(tmp_path: Path) -> None:
    source = tmp_path / "missing.csv"

    result = CliRunner().invoke(app, [str(source)])

    assert result.exit_code == 2
    assert "Error:" in result.stderr


def test_reports_directory_input(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, [str(tmp_path)])

    assert result.exit_code == 2


def test_requires_source_argument() -> None:
    result = CliRunner().invoke(app, [])

    assert result.exit_code == 2
