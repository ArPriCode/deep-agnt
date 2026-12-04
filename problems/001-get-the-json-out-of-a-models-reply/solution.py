import json


def parse_model_json(reply):
    if not isinstance(reply, str):
        return None

    decoder = json.JSONDecoder()
    for idx, ch in enumerate(reply):
        if ch == "{":
            try:
                obj, _ = decoder.raw_decode(reply, idx)
                if isinstance(obj, dict):
                    return obj
            except json.JSONDecodeError:
                continue

    return None
