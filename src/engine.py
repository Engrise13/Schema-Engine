from pathlib import Path
from typing import Annotated

import typer
from openai import OpenAIError

import logic

app = typer.Typer(add_completion=False, rich_markup_mode=None)


@app.command()
def main(
    provider_url: Annotated[
        str,
        typer.Option(
            "--provider-url", "-u", callback=logic.require_text, help="provider URL"
        ),
    ],
    api_key: Annotated[
        str,
        typer.Option("--api-key", "-k", callback=logic.require_text, help="API key"),
    ],
    model_name: Annotated[
        str,
        typer.Option(
            "--model-name", "-m", callback=logic.require_text, help="model name"
        ),
    ],
    user_prompt: Annotated[
        str,
        typer.Option(
            "--user-prompt", "-p", callback=logic.read_prompt, help="text or @path"
        ),
    ],
    json_schema: Annotated[
        Path,
        typer.Option(
            "--json-schema",
            "-j",
            exists=True,
            dir_okay=False,
            readable=True,
            help="path to JSON schema",
        ),
    ],
    system_prompt: Annotated[
        str | None,
        typer.Option(
            "--system-prompt", "-s", callback=logic.read_prompt, help="text or @path"
        ),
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
    schema, output_model = logic.load_schema_and_model(json_schema)
    if input_file is not None:
        user_prompt += "\n\n" + logic.read_input_file(input_file, "--input-file")

    try:
        result = logic.call_openai(
            provider_url=provider_url,
            api_key=api_key,
            model_name=model_name,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=logic.ANALYSIS_TEMPERATURE,
            output_model=output_model,
            json_schema=schema,
        )
    except (OpenAIError, ValueError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc

    typer.echo(result.model_dump_json(indent=2, by_alias=True))


if __name__ == "__main__":
    app()
