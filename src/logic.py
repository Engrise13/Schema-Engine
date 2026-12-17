import json
from pathlib import Path
from typing import NoReturn

import typer
from datamodel_code_generator import (
    DataModelType,
    GenerateConfig,
    InputFileType,
    LiteralType,
    generate_dynamic_module,
)
from datamodel_code_generator import Error as SchemaError
from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError as JSONSchemaError
from jsonschema.exceptions import ValidationError as JSONSchemaValidationError
from jsonschema.protocols import Validator
from jsonschema.validators import validator_for
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam
from pydantic import BaseModel, ValidationError
from pypdf import PdfReader
from pypdf.errors import PyPdfError
from referencing import Registry
from referencing.exceptions import Unresolvable

API_TIMEOUT_SECONDS = 300.0
ANALYSIS_TEMPERATURE = 0.2


def extract_text(file_path: str | Path) -> str:
    path = Path(file_path)
    extension = path.suffix.lower()
    if extension in (".txt", ".md", ".json"):
        try:
            text = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ValueError("text file must be encoded in UTF-8") from exc
        if extension == ".json":
            return text
        return text.strip()

    if extension == ".pdf":
        with path.open("rb") as document_file:
            reader = PdfReader(document_file)
            return "\n".join(page.extract_text() for page in reader.pages).strip()

    raise ValueError(f"expected a TXT, MD, JSON, or PDF file: {path}")


def require_text(value: str) -> str:
    if not value.strip():
        raise typer.BadParameter("value cannot be empty")
    return value


def read_input_file(path: Path, param_hint: str | None = None) -> str:
    try:
        return extract_text(path)
    except (OSError, ValueError, PyPdfError) as exc:
        raise typer.BadParameter(str(exc), param_hint=param_hint) from exc


def read_prompt(value: str | None) -> str | None:
    if value is None or not value.startswith("@"):
        return value

    path = Path(value[1:])
    if not path.is_file():
        raise typer.BadParameter(f"expected a file after @: {value}")

    return read_input_file(path)


def generate(json_schema: dict[str, object]) -> type[BaseModel]:
    if not isinstance(json_schema, dict):
        raise TypeError("JSON schema must be a dictionary")

    config = GenerateConfig(
        input_file_type=InputFileType.JsonSchema,
        output_model_type=DataModelType.PydanticV2BaseModel,
        enum_field_as_literal=LiteralType.All,
        strict_refs=True,
        untrusted_input=True,
    )
    model = generate_dynamic_module(json_schema, config=config).root_class
    if model is None or not issubclass(model, BaseModel):
        raise ValueError("JSON schema did not produce a root pydantic model")

    return model


def load_schema_and_model(path: Path) -> tuple[dict[str, object], type[BaseModel]]:
    try:
        schema = json.loads(path.read_text(encoding="utf-8-sig"))
        return schema, generate(schema)
    except (OSError, ValueError, TypeError, SchemaError) as exc:
        raise typer.BadParameter(str(exc), param_hint="--json-schema") from exc


def build_system_prompt(json_schema: dict[str, object], system_prompt: str | None) -> str:
    schema_text = json.dumps(json_schema, ensure_ascii=False)
    format_instruction = (
        "return only a JSON object that conforms to the following JSON schema. "
        "do not include markdown fences or text outside the JSON object.\n\n"
        f"JSON schema:\n{schema_text}"
    )
    if system_prompt and system_prompt.strip():
        return f"{system_prompt}\n\n{format_instruction}"
    return format_instruction


def build_schema_validator(json_schema: dict[str, object]) -> Validator:
    validator_class = Draft202012Validator
    if "$schema" in json_schema:
        dialect = json_schema["$schema"]
        if not isinstance(dialect, str):
            raise ValueError("JSON schema $schema must be a string")
        validator_class = validator_for(json_schema, default=None)
        if validator_class is None:
            raise ValueError(f"unsupported JSON schema dialect: {dialect}")

    try:
        validator_class.check_schema(json_schema)
    except JSONSchemaError as exc:
        raise ValueError(f"invalid JSON schema at {exc.json_path}: {exc.message}") from exc

    # references must resolve without fetching external resources
    return validator_class(json_schema, registry=Registry())


def reject_json_constant(value: str) -> NoReturn:
    raise ValueError(f"invalid JSON constant: {value}")


def call_openai(
    provider_url: str,
    api_key: str,
    model_name: str,
    system_prompt: str | None,
    user_prompt: str,
    temperature: float,
    *,
    output_model: type[BaseModel],
    json_schema: dict[str, object] | None = None,
) -> BaseModel:
    if json_schema is None:
        json_schema = output_model.model_json_schema()
    validator = build_schema_validator(json_schema)
    messages: list[ChatCompletionMessageParam] = [
        {"role": "system", "content": build_system_prompt(json_schema, system_prompt)},
        {"role": "user", "content": user_prompt},
    ]

    with OpenAI(
        api_key=api_key,
        base_url=provider_url,
        timeout=API_TIMEOUT_SECONDS,
        max_retries=0,
    ) as client:
        response = client.chat.completions.create(
            model=model_name,
            temperature=temperature,
            messages=messages,
            response_format={"type": "json_object"},
        )

    if not response.choices:
        raise ValueError("model returned no choices")

    content = response.choices[0].message.content
    if not isinstance(content, str) or not content.strip():
        raise ValueError("model returned no response text")

    try:
        payload = json.loads(content, parse_constant=reject_json_constant)
    except ValueError as exc:
        raise ValueError(f"model response is not valid JSON: {exc}") from exc

    try:
        validator.validate(payload)
    except JSONSchemaValidationError as exc:
        raise ValueError(
            f"model response failed JSON schema validation at {exc.json_path}: "
            f"violated {exc.validator}"
        ) from exc
    except Unresolvable as exc:
        raise ValueError(f"unresolved JSON schema reference: {exc.ref}") from exc

    try:
        return output_model.model_validate_json(content)
    except ValidationError as exc:
        raise ValueError("model response failed schema validation") from exc
