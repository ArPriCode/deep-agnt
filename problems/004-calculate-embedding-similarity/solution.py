import numpy as np


def cosine_similarity(query, documents):
  query_norm = np.linalg.norm(query)
  doc_norms = np.linalg.norm(documents, axis=1)

  if query_norm == 0:
    return np.zeros(len(documents), dtype=float)

  dots = documents @ query
  denom = query_norm * doc_norms

  return np.divide(
      dots, denom, out=np.zeros_like(dots, dtype=float), where=denom != 0
  )
