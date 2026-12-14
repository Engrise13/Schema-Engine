from datamodel_code_generator import (
    DataModelType,
    GenerateConfig,
    InputFileType,
    LiteralType,
    generate_dynamic_module,
)
from openai import OpenAI
from pydantic import BaseModel, ValidationError

API_TIMEOUT_SECONDS = 300.0


def generate(input_json: dict[str, object]) -> type[BaseModel]:
    if not isinstance(input_json, dict):
        raise TypeError("input JSON must be a dictionary")

    config = GenerateConfig(
        input_file_type=InputFileType.JsonSchema,
        output_model_type=DataModelType.PydanticV2BaseModel,
        enum_field_as_literal=LiteralType.All,
        strict_refs=True,
        untrusted_input=True,
    )
    model = generate_dynamic_module(input_json, config=config).root_class
    if model is None or not issubclass(model, BaseModel):
        raise ValueError("JSON Schema did not produce a root Pydantic model")

    return model


def call_openai(
    provider_url: str,
    api_key: str,
    model_name: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    *,
    output_model: type[BaseModel],
) -> BaseModel:
    with OpenAI(
        api_key=api_key,
        base_url=provider_url,
        timeout=API_TIMEOUT_SECONDS,
        max_retries=0,
    ) as client:
        response = client.chat.completions.create(
            model=model_name,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
        )

    if not response.choices:
        raise ValueError("model returned no choices")

    content = response.choices[0].message.content
    if not isinstance(content, str) or not content.strip():
        raise ValueError("model returned no response text")

    try:
        return output_model.model_validate_json(content)
    except ValidationError as exc:
        raise ValueError("model response failed schema validation") from exc
