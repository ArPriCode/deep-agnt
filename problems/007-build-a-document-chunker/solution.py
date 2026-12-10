def chunk_document(text, chunk_size, overlap):
    words = text.split()
    if not words:
        return []
    
    chunks = []
    step = chunk_size - overlap
    
    for i in range(0, len(words), step):
        chunk = words[i:i + chunk_size]
        chunks.append(" ".join(chunk))
        if i + chunk_size >= len(words):
            break
            
    return chunks
