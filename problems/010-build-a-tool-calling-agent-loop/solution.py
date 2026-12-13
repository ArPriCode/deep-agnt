def run_agent(question, model, tools, max_turns=5):
    """Drive the model until it stops requesting tools.

    Return its final text, or None if max_turns is reached.
    """
    messages = [{"role": "user", "content": question}]

    for _ in range(max_turns):
        response = model.messages.create(messages=messages, tools=tools.specs())
        messages.append({"role": "assistant", "content": response.content})

        tool_calls = [block for block in response.content if block.type == "tool_use"]
        if not tool_calls:
            return response.text

        tool_results = []
        for call in tool_calls:
            try:
                result = tools.run(call.name, call.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": call.id,
                    "content": str(result),
                })
            except Exception as e:
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": call.id,
                    "content": f"unknown tool: {call.name} ({e})",
                    "is_error": True,
                })

        messages.append({"role": "user", "content": tool_results})

    return None
