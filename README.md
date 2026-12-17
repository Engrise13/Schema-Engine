# schema engine

<p align="left">
  <img src="https://img.shields.io/badge/python-3.11%2B-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white" alt="python 3.11+" />
  <img src="https://img.shields.io/badge/openai_API-compatible-412991?style=flat-square&amp;logo=openai&amp;logoColor=white" alt="openai-compatible API" />
  <img src="https://img.shields.io/badge/typer-CLI-009485?style=flat-square" alt="typer CLI" />
  <img src="https://img.shields.io/badge/license-MIT-blue?style=flat-square" alt="MIT license" />
</p>

a python CLI that sends prompts and optional documents to an openai-compatible API, validates responses with pydantic and prints JSON.

## motivation

many AI applications and analyzers follow the same pattern. they send a request to a model and validate its response before using the result.

schema engine aims to make this request and validation layer reusable. applications define their own prompts and JSON schemas, then reuse the same engine as they add more workflows. a change to the shared validation logic can serve every application that uses it.

## quick start

use python 3.11+ and a model that supports JSON mode and `temperature=0.2`. set `OPENAI_API_KEY` and `OPENAI_MODEL` in your shell. from the project root, install the dependencies.

```bash
python -m pip install -r requirements.txt
```

the example extracts room temperature readings from the mixed notes in [`sample_data.md`](sample_data.md). [`sample_schema.json`](sample_schema.json) describes a list of readings with `time` in 24-hour format and `temperature` in degrees celsius.

```bash
python src/engine.py --provider-url https://api.openai.com/v1 \
    --api-key "$OPENAI_API_KEY" --model-name "$OPENAI_MODEL" \
    --user-prompt "extract confirmed room temperature readings, convert them to degrees celsius, remove duplicates, and sort by time" \
    --input-file sample_data.md \
    --json-schema sample_schema.json
```

an example response looks like this.

```json
{
  "readings": [
    { "time": "08:05", "temperature": 19.6 },
    { "time": "08:40", "temperature": 20.1 },
    { "time": "09:15", "temperature": 20.5 },
    { "time": "10:30", "temperature": 21.4 },
    { "time": "11:55", "temperature": 22.0 },
    { "time": "13:20", "temperature": 23.0 },
    { "time": "14:45", "temperature": 24.0 },
    { "time": "16:10", "temperature": 23.6 },
    { "time": "17:35", "temperature": 22.8 },
    { "time": "19:00", "temperature": 21.9 }
  ]
}
```

## CLI options

| option | required | value |
| --- | --- | --- |
| `--provider-url` / `-u` | yes | API base URL |
| `--api-key` / `-k` | yes | provider API key |
| `--model-name` / `-m` | yes | model name |
| `--user-prompt` / `-p` | yes | text or `@path` |
| `--json-schema` / `-j` | yes | path to a JSON schema |
| `--system-prompt` / `-s` | no | extra system instructions as text or `@path` |
| `--input-file` / `-i` | no | path to a document |

to add system instructions, save them in `instructions.md` and pass the document separately.

```bash
python src/engine.py -u https://api.openai.com/v1 -k "$OPENAI_API_KEY" -m "$OPENAI_MODEL" \
    -s @instructions.md -p "extract confirmed room temperature readings in degrees celsius" \
    -i sample_data.md -j sample_schema.json
```

## behavior

- the CLI sends the schema to the provider in the system message and instructs the model to return a JSON object that conforms to it. `--system-prompt` adds custom instructions to that message.
- the CLI appends the input document to the user prompt after a blank line.
- prompt and input files support TXT, MD, JSON and PDF. text files use UTF-8 with or without a BOM. the extractor reads JSON as text and uses the text layer of a PDF.
- the schema file must contain a JSON object. the engine includes the schema in the prompt and validates the response with a generated pydantic model. descriptions guide the model but do not enforce constraints such as the sample’s HH:MM format.
- requests have a 300-second timeout and no automatic retries. the CLI writes errors to stderr.

## python usage

from `src`, load the schema and build the pydantic model with `generate`. `call_openai` returns a validated model instance.

```python
from os import environ
from pathlib import Path

from logic import call_openai, extract_text, generate, load_schema

notes = extract_text("../sample_data.md")
schema = load_schema(Path("../sample_schema.json"))

result = call_openai(
    provider_url="https://api.openai.com/v1",
    api_key=environ["OPENAI_API_KEY"],
    model_name=environ["OPENAI_MODEL"],
    system_prompt=None,
    user_prompt=f"extract confirmed room temperature readings in degrees celsius\n\n{notes}",
    temperature=0.2,
    output_model=generate(schema),
    json_schema=schema,
)
print(result.model_dump_json(indent=2, by_alias=True))
```

## structure

- [`engine.py`](src/engine.py) starts the CLI.
- [`logic.py`](src/logic.py) reads files, builds pydantic models, sends API requests and validates responses.

[MIT license](LICENSE)
