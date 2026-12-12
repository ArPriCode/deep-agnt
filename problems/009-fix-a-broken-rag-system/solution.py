def embed_texts(texts, tokenizer, model):
    encoded = tokenizer(texts, padding=True, truncation=True, return_tensors="pt")
    with torch.no_grad():
        outputs = model(**encoded)
    mask = encoded["attention_mask"].unsqueeze(-1).float()
    pooled = (outputs.last_hidden_state * mask).sum(dim=1) / mask.sum(dim=1)
    embeddings = pooled.numpy()
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    return embeddings / np.maximum(norms, 1e-12)


def chunk_all(documents, size=40, overlap=10):
    chunks = []
    for document in documents:
        words = document.split()
        step = size - overlap
        for start in range(0, len(words), step):
            piece = words[start:start + size]
            if piece:
                chunks.append(" ".join(piece))
            if start + size >= len(words):
                break
    return chunks


def retrieve(question, documents, tokenizer, model, k=3):
    chunks = chunk_all(documents)
    chunk_vectors = embed_texts(chunks, tokenizer, model)
    question_vector = embed_texts([question], tokenizer, model)[0]

    scores = chunk_vectors @ question_vector
    ranked = np.argsort(scores)[::-1]

    results = []
    for position in ranked[:k]:
        results.append((chunks[position], float(scores[position])))
    return results
