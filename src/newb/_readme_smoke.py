"""Run a trusted README example in a fresh working copy."""

from __future__ import annotations

import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

from ._readme import ReadmeExample, first_example
from ._stage import stage_project

_SHELL_TRAP = """trap 'printf "\\nnewb-example-line=%s\\n" "$LINENO" >&2' ERR\n"""
_LOG_TAIL = 65536


def _environment(home: Path) -> dict[str, str]:
    """Keep the interpreter's tools without forwarding the caller's credentials."""
    environment = {
        "HOME": str(home),
        "USERPROFILE": str(home),
        "PATH": os.pathsep.join((str(Path(sys.executable).parent), os.defpath)),
        "LANG": "C.UTF-8",
        "TMPDIR": str(home / "tmp"),
        "GIT_TERMINAL_PROMPT": "0",
        "PIP_NO_INPUT": "1",
    }
    if "SYSTEMROOT" in os.environ:
        environment["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
    return environment


def _run(
    example: ReadmeExample, project: Path, home: Path, timeout: float
) -> tuple[int | None, str, Path]:
    if example.language == "python":
        script = project / ".newb-readme-example.py"
        prefix = ""
        command = [sys.executable, "-s", "-B", str(script)]
    else:
        script = project / ".newb-readme-example.sh"
        prefix = _SHELL_TRAP
        bash = shutil.which("bash", path=_environment(home)["PATH"])
        if bash is None:
            return 127, "bash: command not found", script
        command = [bash, "--noprofile", "--norc", "-Ee", "-o", "pipefail", str(script)]

    # Pick a name that cannot overwrite a file shipped by the package.
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=project,
        prefix=script.stem,
        suffix=script.suffix,
        delete=False,
    ) as handle:
        handle.write(prefix + example.code)
        script = Path(handle.name)
    command[-1] = str(script)
    with tempfile.TemporaryFile() as diagnostics:
        with subprocess.Popen(
            command,
            cwd=project,
            env=_environment(home),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=diagnostics,
            start_new_session=os.name == "posix",
        ) as process:
            try:
                code = process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                if os.name == "posix":
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                else:
                    process.kill()
                process.wait()
                code = None
        diagnostics.seek(max(0, diagnostics.tell() - _LOG_TAIL))
        return code, diagnostics.read().decode("utf-8", errors="replace"), script


def _location(example: ReadmeExample, script: Path, diagnostics: str) -> int:
    if example.language == "python":
        pattern = rf'^\s*File "{re.escape(str(script))}", line (\d+)'
        prefix_lines = 0
    else:
        pattern = rf"^(?:newb-example-line=|{re.escape(str(script))}: line )(\d+)"
        prefix_lines = 1
    lines = re.findall(pattern, diagnostics, re.MULTILINE)
    if lines:
        return max(example.line, example.line + int(lines[-1]) - 1 - prefix_lines)
    return example.line


def _diagnosis(
    code: int | None, diagnostics: str, project: Path, timeout: float
) -> str:
    if code is None:
        return f"timed out after {timeout:g}s"
    missing_file = re.findall(
        r"(?m)^.*?can't open file ['\"]([^'\"]+)['\"]:.*No such file or directory"
        r"|^FileNotFoundError:.*No such file or directory: ['\"]([^'\"]+)['\"]"
        r"|^.*: ([^:\n]+): No such file or directory(?:\s|$)",
        diagnostics,
    )
    if missing_file:
        name = next(part for part in missing_file[-1] if part).strip(" '\"")
        relative = name.removeprefix(str(project) + os.sep)
        return f"missing file {relative}"
    for pattern, label in (
        (
            r"(?m)^ModuleNotFoundError: No module named ['\"]([\w.]+)['\"]",
            "missing module",
        ),
        (r"(?m)(?:^|: )([^:\s]+): command not found$", "missing command"),
    ):
        matches = re.findall(pattern, diagnostics)
        if matches:
            return f"{label} {matches[-1]}"
    errors = re.findall(r"(?m)^([\w.]*(?:Error|Exception))(?::|$)", diagnostics)
    return errors[-1] if errors else f"exit {code}"


def smoke_readme(target: Path, timeout: float) -> tuple[bool, str]:
    """Return a verdict and one line suitable for people and CI logs."""
    target = target.absolute()
    readme = target / "README.md" if target.is_dir() else target
    if target.is_dir() and not readme.is_file():
        readme = next(
            (
                path
                for path in sorted(target.iterdir())
                if path.name.lower() == "readme.md"
            ),
            readme,
        )
    name = readme.parent.name
    location = readme.name
    try:
        example = first_example(readme.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return False, f"{name}: FAIL {location}: missing file {readme.name}"
    except (OSError, ValueError) as exc:
        reason = str(exc) if type(exc) is ValueError else type(exc).__name__
        return False, f"{name}: FAIL {location}: {reason}"
    if example is None:
        return False, f"{name}: FAIL {location}: no fenced Python or shell example"

    with tempfile.TemporaryDirectory(prefix="newb-readme-") as temporary:
        work = Path(temporary)
        project, home = work / "project", work / "home"
        (home / "tmp").mkdir(parents=True)
        try:
            stage_project(readme.parent, project, for_container=False)
            code, diagnostics, script = _run(example, project, home, timeout)
        except (OSError, shutil.Error) as exc:
            return (
                False,
                f"{name}: FAIL {location}:{example.line}: {type(exc).__name__}",
            )
        if code == 0:
            return True, f"{name}: PASS {location}:{example.line}"
        line = _location(example, script, diagnostics)
        reason = _diagnosis(code, diagnostics, project, timeout)
        return False, f"{name}: FAIL {location}:{line}: {reason}"
