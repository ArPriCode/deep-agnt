def decide(scores, upper=0.5, lower=-0.5):
    if any(s > upper for s in scores):
        return "correct"
    if all(s < lower for s in scores):
        return "incorrect"
    return "ambiguous"


def corrective_rag(question, docs, grade, search, upper=0.5, lower=-0.5, keep=0.0):
    doc_scores = [grade(question, doc) for doc in docs]
    action = decide(doc_scores, upper=upper, lower=lower)

    knowledge = []
    seen = set()

    def refine(passages):
        for passage in passages:
            for strip in split_strips(passage):
                if grade(question, strip) > keep and strip not in seen:
                    seen.add(strip)
                    knowledge.append(strip)

    query = None

    if action == "correct":
        refine(docs)
    elif action == "incorrect":
        query = rewrite_query(question)
        web_docs = search(query)
        refine(web_docs)
    else:
        refine(docs)
        query = rewrite_query(question)
        web_docs = search(query)
        refine(web_docs)

    return {
        "action": action,
        "query": query,
        "knowledge": knowledge,
    }
