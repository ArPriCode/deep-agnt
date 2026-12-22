def call_tool(request):
    """Handle an MCP tools/call request."""
    req_id = request.get("id")
    params = request.get("params") or {}
    name = params.get("name")
    arguments = params.get("arguments") or {}

    handler = HANDLERS.get(name)
    if handler is None:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {
                "code": -32602,
                "message": "Invalid params",
            },
        }

    try:
        output = handler(**arguments)
    except Exception as exc:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": f"{type(exc).__name__}: {exc}"}],
                "isError": True,
            },
        }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "result": {
            "content": [{"type": "text", "text": str(output)}],
        },
    }
