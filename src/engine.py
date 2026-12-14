from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from output import print_argument, print_banner

app = typer.Typer(add_completion=False)
console = Console()


@app.command(no_args_is_help=True)
def main(
    input_file: Annotated[
        Path | None,
        typer.Option(
            "--input",
            "-i",
            exists=True,
            dir_okay=False,
            readable=True,
            help="input file",
        ),
    ] = None,
    prompt: Annotated[
        str | None, typer.Option("--prompt", "-p", help="prompt text")
    ] = None,
    json_file: Annotated[
        Path | None,
        typer.Option(
            "--json",
            "-j",
            exists=True,
            dir_okay=False,
            readable=True,
            help="JSON schema file",
        ),
    ] = None,
) -> None:
    if input_file is None and prompt is None and json_file is None:
        raise typer.BadParameter("provide --input, --prompt, or --json")

    print_banner(console)
    for label, value in (
        ("input", input_file),
        ("prompt", prompt),
        ("json", json_file),
    ):
        if value is not None:
            print_argument(console, label, str(value))


if __name__ == "__main__":
    app()
