import typer

import pydlt_wire

app = typer.Typer(help="DLT wire utilities (spec-driven).", add_completion=False)


@app.callback(invoke_without_command=True)
def main(
    version: bool = typer.Option(
        False,
        "--version",
        "-V",
        help="Show version and exit.",
        is_eager=True,
    ),
) -> None:
    """
    Root entrypoint. Add subcommands later via `app.add_typer(...)`.
    """
    if version:
        typer.echo(pydlt_wire.__version__)
        raise typer.Exit()


if __name__ == "__main__":
    app()
