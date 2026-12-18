def reply_text(reply):
    parts = [
        block.get("text", "")
        for block in reply.get("content", [])
        if block.get("type") == "text"
    ]
    return "".join(parts).strip()


import re


def parse_lines(text):
    seen = set()
    result = []
    for line in text.splitlines():
        line = line.strip()
        line = re.sub(r"^(?:\d+[.)]|[-*])\s+", "", line)
        line = line.strip("*\"' ")
        if line and line not in seen:
            seen.add(line)
            result.append(line)
    return result
