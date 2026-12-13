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
