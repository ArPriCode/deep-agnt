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


def dedupe_questions(questions, threshold=0.8):
    kept = []
    kept_sets = []
    
    for q in questions:
        terms = set(tokenize(q))
        is_duplicate = False
        
        for k_terms in kept_sets:
            if not terms and not k_terms:
                is_duplicate = True
                break
            union = terms | k_terms
            if union:
                similarity = len(terms & k_terms) / len(union)
                if similarity >= threshold:
                    is_duplicate = True
                    break
                    
        if not is_duplicate:
            kept.append(q)
            kept_sets.append(terms)
            
    return kept
