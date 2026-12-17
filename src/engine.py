from pathlib import Path
from typing import Annotated

import typer
from datamodel_code_generator import Error as SchemaError
from openai import OpenAIError
from pypdf.errors import PyPdfError

import logic

app = typer.Typer(add_completion=False, rich_markup_mode=None)


def require_text(value: str) -> str:
    if not value.strip():
        raise typer.BadParameter("value cannot be empty")
    return value


def read_input_file(path: Path, param_hint: str | None = None) -> str:
    try:
        return logic.extract_text(path)
    except (OSError, ValueError, PyPdfError) as exc:
        raise typer.BadParameter(str(exc), param_hint=param_hint) from exc


def read_prompt(value: str | None) -> str | None:
    if value is None or not value.startswith("@"):
        return value

    path = Path(value[1:])
    if not path.is_file():
        raise typer.BadParameter(f"expected a file after @: {value}")

    return read_input_file(path)


@app.command()
def main(
    provider_url: Annotated[
        str,
        typer.Option(
            "--provider-url", "-u", callback=require_text, help="provider URL"
        ),
    ],
    api_key: Annotated[
        str,
        typer.Option("--api-key", "-k", callback=require_text, help="API key"),
    ],
    model_name: Annotated[
        str,
        typer.Option("--model-name", "-m", callback=require_text, help="model name"),
    ],
    user_prompt: Annotated[
        str,
        typer.Option("--user-prompt", "-p", callback=read_prompt, help="text or @path"),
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
            "--system-prompt", "-s", callback=read_prompt, help="text or @path"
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
    try:
        schema = logic.load_schema(json_schema)
        output_model = logic.generate(schema)
    except (OSError, TypeError, ValueError, SchemaError) as exc:
        raise typer.BadParameter(str(exc), param_hint="--json-schema") from exc

    if input_file is not None:
        user_prompt += "\n\n" + read_input_file(input_file, "--input-file")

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
