# Schema Engine

a planned engine that takes model API settings, a prompt, a file or data supplied directly, and an output schema. it returns a structured response that conforms to the schema.

## motivation

many AI apps repeat the same workflow: prepare input, call a model API, and validate the response against a schema. Schema Engine puts that workflow in one place. to use it for a new task, supply the prompt, the data, and the schema for the result you want.

## planned behavior

1. use the supplied API settings to connect to a model.
2. send the prompt and the contents of the file or the supplied data to the model.
3. validate the model response against the output schema and return the structured result.

for example, provide a chat log, a prompt asking for a summary and action items, and a schema with a `summary` string and an `action_items` list. the engine returns a result with those fields for the app to use.

## CLI placeholder

from the project root, install the dependencies and run the CLI with a user prompt and a schema file.

```bash
python -m pip install -r requirements.txt
python src/engine.py --user-prompt "explain recursion" --json schema.json
python src/engine.py -p "summarize" -j schema.json -s "write one sentence" --input-file input.txt
```

`--user-prompt` (`-p`) and `--json` (`-j`) are required. `--system-prompt` (`-s`) and `--input-file` (`-i`) are optional. `--input-file` and `--json` expect paths to existing readable files. the CLI placeholder displays the banner.

## generate a model

from `src`, call `generate` with a dictionary containing a JSON Schema. it returns the root Pydantic model class. references must resolve within the schema dictionary.

```python
from logic import generate

schema = {
    "type": "object",
    "properties": {"summary": {"type": "string"}},
    "required": ["summary"],
}
model = generate(schema)
result = model.model_validate({"summary": "the meeting ended"})
```

## structure

- [`src/engine.py`](src/engine.py) is the CLI entry point and engine placeholder.
- [`src/logic.py`](src/logic.py) generates Pydantic models from JSON Schema dictionaries.
- [`src/output.py`](src/output.py) renders the banner.
- [`src/data.py`](src/data.py) stores the banner text.

[MIT license](LICENSE)
