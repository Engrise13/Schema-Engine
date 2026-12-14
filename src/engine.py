from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from output import print_banner

app = typer.Typer(add_completion=False)
console = Console()


@app.command()
def main(
    user_prompt: Annotated[
        str, typer.Option("--user-prompt", "-p", help="user prompt text")
    ],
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
    system_prompt: Annotated[
        str | None, typer.Option("--system-prompt", "-s", help="system prompt text")
    ] = None,
    input_file: Annotated[
        Path | None,
        typer.Option(
            "--input-file",
            "-i",
            exists=True,
            dir_okay=False,
            readable=True,
            help="input file",
        ),
    ] = None,
) -> None:
    print_banner(console)


if __name__ == "__main__":
    app()
