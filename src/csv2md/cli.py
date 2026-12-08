# Copyright (c) 2026 lz21651028-pixel
"""Convert CSV records to a Markdown table using tabulate."""

import csv
from dataclasses import dataclass
from html import escape
from io import StringIO
from pathlib import Path
from typing import Annotated, Final, override

import typer
from tabulate import tabulate

app: Final = typer.Typer(add_completion=False)


@dataclass(frozen=True, slots=True)
class CsvInputError(Exception):
    """Describe an invalid CSV record or header."""

    reason: str

    @override
    def __str__(self) -> str:
        """Return the validation failure for the CLI."""
        return self.reason


def escape_cell(value: str) -> str:
    """Escape inline Markdown and HTML while retaining quoted line breaks."""
    cell = escape(value.strip(), quote=False)
    for symbol in ("\\", "`", "*", "_", "[", "]"):
        cell = cell.replace(symbol, "\\" + symbol)
    return (
        cell.replace("|", "&#124;")
        .replace("\r\n", "<br>")
        .replace("\r", "<br>")
        .replace("\n", "<br>")
    )


def to_markdown(text: str) -> str:
    """Parse a header-first CSV and render rows without numeric conversion."""
    if "\x00" in text:
        raise CsvInputError(reason="CSV contains a NUL character")
    with StringIO(text.removeprefix("\ufeff"), newline="") as stream:
        rows = [row for row in csv.reader(stream, strict=True) if row]
    if not rows:
        raise CsvInputError(reason="CSV is empty; a header row is required")
    headers, *records = rows
    if any(not heading.strip() for heading in headers):
        raise CsvInputError(reason="Every header must have a non-empty name")
    for number, record in enumerate(records, start=1):
        if len(record) != len(headers):
            raise CsvInputError(
                reason=f"Record {number}: {len(record)} fields; expected {len(headers)}"
            )
    return tabulate(
        [[escape_cell(cell) for cell in record] for record in records],
        headers=[escape_cell(heading) for heading in headers],
        tablefmt="github",
        disable_numparse=True,
    )


@app.command()
def convert(
    source: Annotated[Path, typer.Argument(help="UTF-8 CSV file with a header row")],
    output: Annotated[
        Path | None, typer.Option("--output", "-o", help="New Markdown file to create")
    ] = None,
) -> None:
    """Convert CSV to Markdown; print to stdout or create a new output file."""
    try:
        with source.open(encoding="utf-8-sig", newline="") as stream:
            markdown = to_markdown(stream.read())
        if output is not None:
            with output.open("x", encoding="utf-8", newline="\n") as stream:
                _ = stream.write(markdown + "\n")
        else:
            typer.echo(markdown)
    except (OSError, UnicodeError, csv.Error, CsvInputError) as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(2) from error
