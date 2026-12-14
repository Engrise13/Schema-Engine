from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from output import print_banner

app = typer.Typer(add_completion=False)
console = Console()


@app.command()
def main(
    input_file: Annotated[
        Path,
        typer.Option(
            "--input",
            "-i",
            exists=True,
            dir_okay=False,
            readable=True,
            help="input file",
        ),
    ],
    prompt: Annotated[str, typer.Option("--prompt", "-p", help="prompt text")],
    json_file: Annotated[
        Path,
        typer.Option(
            "--json",
            "-j",
            exists=True,
            dir_okay=False,
            readable=True,
            help="JSON schema file",
        ),
    ],
) -> None:
    print_banner(console)


if __name__ == "__main__":
    app()
