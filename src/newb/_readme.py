"""Extract a runnable Markdown example without interpreting its prose."""

from __future__ import annotations

import re
import textwrap
from collections.abc import Iterator
from dataclasses import dataclass

_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_SHELL = {"bash", "sh", "shell", "console", "shell-session"}
_PYTHON = {"python", "python3", "py"}
_INSTALL = re.compile(
    r"^\s*(?:(?:uv\s+)?pip[\d.]*\s+install|"
    r"python[\d.]*\s+-m\s+pip\s+install|pipx\s+install|"
    r"conda\s+install|mamba\s+install|uv\s+(?:add|sync))(?:\s|$)"
)


@dataclass(frozen=True)
class ReadmeExample:
    language: str
    line: int
    code: str


def _fenced_blocks(markdown: str) -> Iterator[tuple[str, int, list[str]]]:
    lines = iter(enumerate(markdown.splitlines(), 1))
    for number, line in lines:
        opening = _FENCE.match(line)
        if opening is None:
            continue
        fence, info = opening.groups()
        if fence[0] == "`" and "`" in info:
            continue
        block = []
        for _, content in lines:
            closing = _FENCE.match(content)
            if closing:
                marks, tail = closing.groups()
                if (
                    marks[0] == fence[0]
                    and len(marks) >= len(fence)
                    and not tail.strip()
                ):
                    break
            block.append(content)
        language = (info.strip().split() or [""])[0].lower()
        yield language, number + 1, block


def _shell_lines(language: str, lines: list[str]) -> list[str]:
    if language in {"console", "shell-session"} or any(
        line.startswith("$ ") for line in lines
    ):
        commands = []
        continued = False
        for line in lines:
            command = ""
            if line.startswith("$ ") or (continued and line.startswith("> ")):
                command = line[2:]
            commands.append(command)
            continued = command.rstrip().endswith("\\")
        lines = commands
    result = []
    for line in lines:
        if _INSTALL.match(line):
            if re.search(r"[;&|]|\\\s*$", line):
                raise ValueError("put installation in a separate code block")
            line = ""
        result.append(line)
    return result


def first_example(markdown: str) -> ReadmeExample | None:
    """Return the first Python or shell block with example code and its source line."""
    for language, start, block in _fenced_blocks(markdown):
        if language not in _PYTHON | _SHELL:
            continue
        lines = textwrap.dedent("\n".join(block)).split("\n")
        if language in _SHELL:
            lines = _shell_lines(language, lines)
        for offset, line in enumerate(lines):
            if line.strip() and not line.lstrip().startswith("#"):
                return ReadmeExample(
                    "python" if language in _PYTHON else "shell",
                    start + offset,
                    "\n".join(lines[offset:]) + "\n",
                )
    return None
