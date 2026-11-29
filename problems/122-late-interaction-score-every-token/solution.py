def maxsim(query, doc):
    q_vecs = [normalize(v) for t, v in encode_query(query) if not skipped(t)]
    d_vecs = [normalize(v) for t, v in encode_doc(doc) if not skipped(t)]
    if not q_vecs or not d_vecs:
        return 0.0
    return sum(max(dot(q, d) for d in d_vecs) for q in q_vecs)


def rank(query, docs):
    scored = [(doc_id, maxsim(query, text)) for doc_id, text in docs.items()]
    return sorted(scored, key=lambda item: (-item[1], item[0]))
