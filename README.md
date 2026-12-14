# Schema Engine

<p align="left">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/OpenAI_API-Compatible-412991?style=flat-square&amp;logo=openai&amp;logoColor=white" alt="OpenAI-compatible API" />
  <img src="https://img.shields.io/badge/Pydantic-v2-E92063?style=flat-square&amp;logo=pydantic&amp;logoColor=white" alt="Pydantic v2" />
  <img src="https://img.shields.io/badge/Typer-CLI-009485?style=flat-square" alt="Typer CLI" />
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="MIT license" />
</p>

a Python CLI that sends prompts and optional documents to an OpenAI-compatible API, validates responses against a JSON Schema and prints JSON.

## quick start

use Python 3.11+ and a model that supports JSON mode and `temperature=0.2`. set `OPENAI_API_KEY` and `OPENAI_MODEL` in your shell. from the project root, install the dependencies.

```bash
python -m pip install -r requirements.txt
```

save this JSON Schema as `schema.json`.

```json
{
  "type": "object",
  "properties": {"summary": {"type": "string"}},
  "required": ["summary"]
}
```

describe the expected fields in the prompt. the schema stays local.

```bash
python src/engine.py --provider-url https://api.openai.com/v1 \
    --api-key "$OPENAI_API_KEY" --model-name "$OPENAI_MODEL" \
    --user-prompt "explain recursion in a JSON object with a summary field" \
    --json-schema schema.json
```

an example response looks like this.

```json
{
  "summary": "recursion solves a problem by applying the same rule to smaller cases until it reaches a base case."
}
```

## CLI options

| option | required | value |
| --- | --- | --- |
| `--provider-url` / `-u` | yes | API base URL |
| `--api-key` / `-k` | yes | provider API key |
| `--model-name` / `-m` | yes | model name |
| `--user-prompt` / `-p` | yes | text or `@path` |
| `--json-schema` / `-j` | yes | path to a JSON Schema |
| `--system-prompt` / `-s` | no | text or `@path` |
| `--input-file` / `-i` | no | path to a document |

to summarize a document, put the instructions in `instructions.md` and pass the document separately.

```bash
python src/engine.py -u https://api.openai.com/v1 -k "$OPENAI_API_KEY" -m "$OPENAI_MODEL" \
    -s @instructions.md -p "return a JSON object with a summary field" \
    -i notes.pdf -j schema.json
```

## behavior

- both prompts accept literal text or a file path starting with `@`. the CLI appends the input document to the user prompt after a blank line.
- prompt and input files support TXT, MD, JSON and PDF. text files use UTF-8 with or without a BOM. the extractor reads JSON as text and uses the text layer of a PDF.
- the schema file must contain a JSON object. references must resolve within that document.
- requests have a 300-second timeout and no automatic retries. the CLI writes errors to stderr.

## Python usage

from `src`, read the schema and validate a response locally.

```python
import json

from logic import extract_text, generate

json_schema = json.loads(extract_text("../schema.json"))
model = generate(json_schema)
result = model.model_validate({"summary": "the meeting ended"})
print(result.model_dump_json(by_alias=True))
```

to request a response with the same model, pass it to `call_openai`.

```python
from os import environ

from logic import call_openai

result = call_openai(
    provider_url="https://api.openai.com/v1",
    api_key=environ["OPENAI_API_KEY"],
    model_name=environ["OPENAI_MODEL"],
    system_prompt='return a JSON object with a "summary" field containing one sentence',
    user_prompt="the meeting ended and the team agreed to send notes",
    temperature=0.2,
    output_model=model,
)
print(result.model_dump_json(by_alias=True))
```

## structure

- [`engine.py`](src/engine.py) starts the CLI.
- [`logic.py`](src/logic.py) reads files, builds Pydantic models and validates Chat Completions responses.

[MIT license](LICENSE)
