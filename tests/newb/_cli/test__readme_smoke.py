"""Exercise the command with actual example processes."""

import os
import shutil

import pytest
from click.testing import CliRunner

from newb._cli import main


@pytest.fixture
def project(tmp_path):
    folder = tmp_path / "package"
    folder.mkdir()
    return folder


@pytest.mark.parametrize(
    ("example", "expected"),
    [
        ('print("example output")', (0, "package: PASS README.md:3\n")),
        (
            'print("example output")\nopen("data.tsv")',
            (1, "package: FAIL README.md:4: missing file data.tsv\n"),
        ),
        (
            "import newb_nonexistent_test_module",
            (
                1,
                "package: FAIL README.md:3: missing module newb_nonexistent_test_module\n",
            ),
        ),
        (
            'raise ValueError("private example output")',
            (1, "package: FAIL README.md:3: ValueError\n"),
        ),
    ],
)
def test_readme_smoke_python(project, example, expected):
    # Arrange
    (project / "README.md").write_text(f"# Example\n```python\n{example}\n```\n")

    # Act
    result = CliRunner().invoke(main, ["check-readme", str(project)])

    # Assert
    assert (result.exit_code, result.output) == expected


@pytest.mark.skipif(shutil.which("bash") is None, reason="requires bash")
def test_readme_smoke_shell_reports_first_failing_line(project):
    # Arrange
    (project / "README.md").write_text(
        "# Example\n```console\n$ echo start\nstart\n$ cat missing.txt\n$ echo end\n```\n"
    )

    # Act
    result = CliRunner().invoke(main, ["check-readme", str(project)])

    # Assert
    assert (result.exit_code, result.output) == (
        1,
        "package: FAIL README.md:5: missing file missing.txt\n",
    )


@pytest.mark.skipif(
    os.name != "posix" or shutil.which("bash") is None, reason="requires POSIX bash"
)
def test_readme_smoke_preserves_executable_files(project):
    # Arrange
    example = project / "example.sh"
    example.write_text("#!/bin/sh\nexit 0\n")
    example.chmod(0o755)
    (project / "README.md").write_text("```bash\n./example.sh\n```\n")

    # Act
    result = CliRunner().invoke(main, ["check-readme", str(project)])

    # Assert
    assert (result.exit_code, result.output) == (0, "package: PASS README.md:2\n")


def test_readme_smoke_uses_a_clean_copy_and_home(project, env_save_restore):
    # Arrange
    env_save_restore("NEWB_ANTHROPIC_API_KEY", "dummy-value")
    (project / "README.md").write_text(
        "```python\nimport os\nfrom pathlib import Path\n"
        "assert 'NEWB_ANTHROPIC_API_KEY' not in os.environ\n"
        "assert not Path('.env').exists()\n"
        "assert set(Path.home().iterdir()) == {Path.home() / 'tmp'}\n"
        "assert Path('input.csv').read_text() == 'example'\n"
        "Path('created.csv').touch()\n```\n"
    )
    (project / "input.csv").write_text("example")
    (project / ".env").write_text("EXAMPLE=dummy\n")

    # Act
    result = CliRunner().invoke(main, ["check-readme", str(project)])

    # Assert
    assert (result.exit_code, result.output, (project / "created.csv").exists()) == (
        0,
        "package: PASS README.md:2\n",
        False,
    )


def test_readme_smoke_times_out(project):
    # Arrange
    (project / "README.md").write_text("```python\nimport time\ntime.sleep(60)\n```\n")

    # Act
    result = CliRunner().invoke(
        main, ["check-readme", str(project), "--timeout", "0.1"]
    )

    # Assert
    assert (result.exit_code, result.output) == (
        1,
        "package: FAIL README.md:2: timed out after 0.1s\n",
    )


def test_readme_smoke_reports_missing_readme(project):
    # Arrange
    args = ["check-readme", str(project)]

    # Act
    result = CliRunner().invoke(main, args)

    # Assert
    assert (result.exit_code, result.output) == (
        1,
        "package: FAIL README.md: missing file README.md\n",
    )
