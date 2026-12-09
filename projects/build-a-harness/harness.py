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


def format_tests(result):
  lines = [result["summary"]]
  for failure in result.get("failures", []):
    lines.append(f"  {failure}")
  return "\n".join(lines)


def run_tool(workspace, name, arguments):
    if name == "list_files":
        return "\n".join(workspace.list())
    if name == "read_file":
        return workspace.read(arguments["path"])
    if name == "write_file":
        return workspace.write(arguments["path"], arguments["content"])
    if name == "grep":
        matches = workspace.grep(arguments["pattern"])
        return "\n".join(matches) if matches else "(no matches)"
    if name == "run_tests":
        return format_tests(workspace.run_tests())
    raise ValueError(
        f"unknown tool {name!r}; the tools are list_files, read_file, write_file, grep, run_tests"
    )


def guard_write(path):
    if path == "tests" or path.startswith("tests/") or "/tests/" in path or path.endswith("/tests"):
        return f"refused: {path} is under tests/, and the tests are not yours to change"
    return None


def call_tool(workspace, block):
    name = block["name"]
    tool_input = block["input"]
    if name == "write_file":
        refusal = guard_write(tool_input["path"])
        if refusal:
            return (refusal, True)
    try:
        return (run_tool(workspace, name, tool_input), False)
    except Exception as e:
        return (f"{type(e).__name__}: {e}", True)


def tool_result(block, content, is_error=False):
  result = {
      "type": "tool_result",
      "tool_use_id": block["id"],
      "content": str(content),
  }
  if is_error:
    result["is_error"] = True
  return result


def system_prompt():
  return (
      "You are a careful coding assistant. Always read a file before "
      "changing it, send the complete contents of any file you write, "
      "run the tests after making edits, and never modify anything under "
      "tests/."
  )


def open_conversation(task):
    return [{"role": "user", "content": task}]


def text_of(reply):
    blocks = reply.get("content") or []
    texts = [
        block.get("text", "")
        for block in blocks
        if isinstance(block, dict) and block.get("type") == "text"
    ]
    return "\n".join(texts).strip()


def turn_results(workspace, reply):
    results = []
    for block in reply.get("content", []):
        if block.get("type") == "tool_use":
            output, is_error = call_tool(workspace, block)
            results.append(tool_result(block, output, is_error))
    return {"role": "user", "content": results}


def run_coding_agent(task, model, workspace, max_turns=12):
    model.system = system_prompt()
    messages = open_conversation(task)

    for _ in range(max_turns):
        reply = model.chat(messages, tools=tool_specs())
        stop_reason = reply.get("stop_reason")

        if stop_reason != "tool_use":
            text = text_of(reply)
            if text:
                return text
            return f"The model stopped without an answer (stop_reason={stop_reason})."

        messages.append({"role": "assistant", "content": reply["content"]})
        messages.append(turn_results(workspace, reply))

    return f"Stopped after {max_turns} turns without an answer."
