def stem(word):
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[:-len(suffix)]
            break
    if word.endswith("e"):
        word = word[:-1]
    return word


import re

def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [stem(w) for w in words if w not in STOPWORDS and len(w) >= 2]


def build_index(docs):
    index = {}
    for doc in docs:
        doc_id = doc["id"]
        for term in tokenize(doc["text"]):
            if term not in index:
                index[term] = {}
            index[term][doc_id] = index[term].get(doc_id, 0) + 1
    return index


import math


def score(index, n_docs, query):
    scores = {}
    for term in tokenize(query):
        postings = index.get(term)
        if not postings:
            continue
        weight = math.log(1 + n_docs / len(postings))
        for doc_id, count in postings.items():
            scores[doc_id] = scores.get(doc_id, 0.0) + count * weight
    return {doc_id: round(total, 3) for doc_id, total in scores.items()}


def snippet(text: str, terms: list[str], width: int = 90) -> str:
    lower_text = text.lower()
    positions = [lower_text.find(term.lower()) for term in terms]
    valid_positions = [pos for pos in positions if pos != -1]

    if not valid_positions:
        start = 0
    else:
        first_pos = min(valid_positions)
        start = max(0, first_pos - width // 3)
        if start > 0:
            next_space = text.find(" ", start)
            if next_space != -1:
                start = next_space + 1

    window = text[start : start + width]
    end = start + len(window)

    if end < len(text):
        last_space = window.rfind(" ")
        if last_space != -1:
            window = window[:last_space]

    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(text) else ""
    return f"{prefix}{window}{suffix}"
