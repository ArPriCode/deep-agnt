def recall_at_k(retrieved, relevant, k):
    if not relevant:
        return 0.0
    top_k = set(retrieved[:k])
    return len(top_k & set(relevant)) / len(relevant)


def mrr(runs):
    if not runs:
        return 0.0
    total = 0.0
    for retrieved, relevant in runs:
        relevant_set = set(relevant)
        for rank, doc in enumerate(retrieved, start=1):
            if doc in relevant_set:
                total += 1.0 / rank
                break
    return total / len(runs)
