def checked_call(registry, name, arguments, schema):
    """Validate arguments against the schema, then call. Returns (ok, value)."""
    properties = schema.get("properties", {})
    required = schema.get("required", [])

    # 1. Check required fields
    for field in required:
        if field not in arguments:
            return (False, f"missing required argument '{field}'")

    # 2. Check for unexpected fields and validate types
    for field, value in arguments.items():
        if field not in properties:
            return (False, f"unexpected argument '{field}'")

        expected_type = properties[field].get("type")
        if expected_type == "number":
            if not (isinstance(value, (int, float)) and not isinstance(value, bool)):
                return (False, f"argument '{field}' must be number")
        elif expected_type == "string":
            if not isinstance(value, str):
                return (False, f"argument '{field}' must be string")
        elif expected_type == "boolean":
            if not isinstance(value, bool):
                return (False, f"argument '{field}' must be boolean")

    # 3. Call the tool through the registry
    try:
        result = registry.call(name, arguments)
        return (True, result)
    except ToolError as e:
        return (False, str(e))
