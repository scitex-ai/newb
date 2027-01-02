"""One-line, local README example check."""

import math
from pathlib import Path

import click

from .._readme_smoke import smoke_readme


def _finite_timeout(
    ctx: click.Context, parameter: click.Parameter, timeout: float
) -> float:
    if not math.isfinite(timeout):
        raise click.BadParameter("must be finite", ctx=ctx, param=parameter)
    return timeout


@click.command("check-readme")
@click.argument("target", default=".", type=click.Path(path_type=Path))
@click.option(
    "--timeout",
    default=30,
    type=click.FloatRange(min=0, min_open=True, max=3600),
    callback=_finite_timeout,
    show_default=True,
)
@click.pass_context
def readme_smoke(ctx: click.Context, target: Path, timeout: float) -> None:
    """Try the first Python or shell example from a trusted README.

    Run after installing the package and its example dependencies. The example
    runs with your local permissions in a temporary project copy and fresh home.
    The copy is no sandbox: run only READMEs you trust.
    Standalone install lines are skipped. No account or API key is required.
    Returns one line and exit status 0 on success or 1 on failure.

    \b
    Example:
      $ newb check-readme .
    """
    passed, summary = smoke_readme(target, timeout)
    click.echo("".join(char if char.isprintable() else " " for char in summary))
    ctx.exit(0 if passed else 1)
