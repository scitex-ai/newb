"""One-line, local README example check."""

from pathlib import Path

import click

from .._readme_smoke import smoke_readme


@click.command("check-readme")
@click.argument("target", default=".", type=click.Path(path_type=Path))
@click.option(
    "--timeout",
    default=30,
    type=click.FloatRange(min=0, min_open=True, max=3600),
    show_default=True,
)
@click.pass_context
def readme_smoke(ctx: click.Context, target: Path, timeout: float) -> None:
    """Try the first Python or shell example from a trusted README.

    Run after installing the package and its example dependencies. The example
    runs with your local permissions in a temporary project copy and fresh home.
    Standalone install lines are skipped. No account or API key is required.
    Returns one line and exit status 0 on success or 1 on failure.

    \b
    Example:
      $ newb check-readme .
    """
    passed, summary = smoke_readme(target, timeout)
    click.echo("".join(char if char.isprintable() else " " for char in summary))
    ctx.exit(0 if passed else 1)
