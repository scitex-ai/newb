"""Tests for `_stage.stage_project` — what enters the staged copy.

A real git repository is created in a tmp dir; nothing is mocked.
"""

from __future__ import annotations

import os
import subprocess
import sys

import pytest

from newb._stage import stage_project


@pytest.fixture
def _staged_names(tmp_path):
    """Stage a real git repo holding awkward file names; return what arrived."""
    src = tmp_path / "pkg"
    (src / "docs").mkdir(parents=True)
    (src / "README.md").write_text("# pkg\n")
    (src / "docs" / "使い方.md").write_text("# usage\n", encoding="utf-8")
    (src / 'say "hi".md').write_text("# quoted\n")
    (src / ".gitignore").write_text("secret.txt\n")
    (src / "secret.txt").write_text("ignored\n")
    subprocess.run(["git", "init", "-q", str(src)], check=True)
    dst = tmp_path / "stage"
    stage_project(src, dst)
    return {p.relative_to(dst).as_posix() for p in dst.rglob("*") if p.is_file()}


def test_stage_project_keeps_file_with_non_ascii_name(_staged_names):
    # Arrange
    name = "docs/使い方.md"
    # Act
    present = name in _staged_names
    # Assert
    assert present


def test_stage_project_keeps_file_with_quote_in_name(_staged_names):
    # Arrange
    name = 'say "hi".md'
    # Act
    present = name in _staged_names
    # Assert
    assert present


def test_stage_project_leaves_gitignored_file_out(_staged_names):
    # Arrange
    name = "secret.txt"
    # Act
    present = name in _staged_names
    # Assert
    assert not present


@pytest.mark.skipif(
    sys.platform == "darwin", reason="macOS accepts only UTF-8 file names"
)
def test_stage_project_survives_name_that_is_not_utf8(tmp_path):
    # Arrange
    src = tmp_path / "pkg"
    src.mkdir()
    name = os.fsdecode(b"caf\xe9.md")
    (src / name).write_text("# latin-1 name\n")
    subprocess.run(["git", "init", "-q", str(src)], check=True)
    # Act
    stage_project(src, tmp_path / "stage")
    # Assert
    assert (tmp_path / "stage" / name).is_file()
