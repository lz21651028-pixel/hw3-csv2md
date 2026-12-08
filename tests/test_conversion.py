# Copyright (c) 2026 lz21651028-pixel
"""Behavior checks for header-first CSV conversion."""

import csv

import pytest

from csv2md.cli import CsvInputError, to_markdown


def test_preserves_identifiers_and_decimal_text() -> None:
    source = "编号,数值\n00123,1.00\n00000,1e3\n"

    markdown = to_markdown(source)

    assert "00123" in markdown
    assert "00000" in markdown
    assert "1.00" in markdown
    assert "1e3" in markdown


def test_reads_chinese_and_quoted_commas() -> None:
    source = '项目,说明\n测试,"检查跳转,保留顺序"\n'

    markdown = to_markdown(source)

    assert "测试" in markdown
    assert "检查跳转,保留顺序" in markdown
    assert len(markdown.splitlines()) == 3


def test_retains_empty_cell() -> None:
    source = "a,b,c\nleft,,right\n"

    markdown = to_markdown(source)

    assert [cell.strip() for cell in markdown.splitlines()[2].split("|")[1:-1]] == [
        "left",
        "",
        "right",
    ]


def test_bom_and_blank_lines() -> None:
    source = "\ufeffa,b\r\n\r\nfirst,second\r\n"

    markdown = to_markdown(source)

    assert "\ufeff" not in markdown
    assert len(markdown.splitlines()) == 3
    assert "first" in markdown


def test_header_only_produces_empty_table() -> None:
    source = "name,value\n"

    markdown = to_markdown(source)

    assert len(markdown.splitlines()) == 2
    assert "name" in markdown
    assert "value" in markdown


def test_escapes_pipes_in_header_and_cell() -> None:
    source = '"a|b",c\n"left|right",ok\n'

    markdown = to_markdown(source)

    assert "a&#124;b" in markdown
    assert "left&#124;right" in markdown
    assert all(line.count("|") == 3 for line in markdown.splitlines())


def test_quoted_newlines_stay_in_one_table_row() -> None:
    source = 'a,b\n"第一行\r\n第二行",value\n'

    markdown = to_markdown(source)

    assert "第一行<br>第二行" in markdown
    assert len(markdown.splitlines()) == 3


def test_escapes_html_and_markdown() -> None:
    source = 'value\n"<img> *text* [x] `y` \\path"\n'

    markdown = to_markdown(source)

    assert "&lt;img&gt;" in markdown
    assert "\\*text\\*" in markdown
    assert "\\[x\\]" in markdown
    assert "\\`y\\`" in markdown
    assert "\\\\path" in markdown


@pytest.mark.parametrize(
    "source",
    ["", "\n\n", "a,\n1,2", "a,b\n1", "a,b\n1,2,3", "a\n\x00"],
)
def test_rejects_invalid_records(source: str) -> None:
    with pytest.raises(CsvInputError):
        _ = to_markdown(source)


def test_rejects_unclosed_quote() -> None:
    source = 'a,b\n"unclosed,value\n'

    with pytest.raises(csv.Error):
        _ = to_markdown(source)
