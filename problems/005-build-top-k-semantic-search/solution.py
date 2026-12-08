import numpy as np


def top_k_search(query, documents, k):
    """Return the k most similar documents as [(index, score), ...], best first."""
    if k <= 0:
        return []
    
    scores = cosine_similarity(query, documents)
    
    # Pair each index with its plain Python float score
    indexed_scores = [(i, float(score)) for i, score in enumerate(scores)]
    
    # Sort by score descending (-x[1]), then by index ascending (x[0]) for tie-breaking
    indexed_scores.sort(key=lambda x: (-x[1], x[0]))
    
    return indexed_scores[:k]
