def tool_spec(name, description, properties=None, required=None):
    return {
        "name": name,
        "description": description,
        "input_schema": {
            "type": "object",
            "properties": dict(properties) if properties is not None else {},
            "required": list(required) if required is not None else [],
        },
    }


def _make_spec(name, description, params=None):
    params = params or {}
    return {
        "name": name,
        "description": description,
        "input_schema": {
            "type": "object",
            "properties": {
                k: {"type": "string", "description": v}
                for k, v in params.items()
            },
            "required": list(params.keys()),
        },
    }


def tool_specs():
    return [
        _make_spec("list_files", "List all files in the repository."),
        _make_spec("read_file", "Read the contents of a file at path.", {"path": "Path to the file to read."}),
        _make_spec(
            "write_file",
            "Write the complete content to a file at path. Do not modify or write to files under tests/.",
            {
                "path": "Path to the file to write.",
                "content": "Complete content to write to the file.",
            },
        ),
        _make_spec("grep", "Search for a pattern across files in the repository.", {"pattern": "Pattern to search for."}),
        _make_spec("run_tests", "Run the test suite and return the results."),
    ]
