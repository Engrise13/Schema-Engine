from datamodel_code_generator import (
    DataModelType,
    GenerateConfig,
    InputFileType,
    LiteralType,
    generate_dynamic_module,
)
from pydantic import BaseModel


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
