def _call_llm(llm, prompt):
    """Call the LLM using whichever text-generation method it exposes."""
    for method_name in ("generate", "ask", "chat", "complete", "invoke"):
        method = getattr(llm, method_name, None)
        if callable(method):
            res = method(prompt)
            return res if isinstance(res, str) else str(res)
    if callable(llm):
        res = llm(prompt)
        return res if isinstance(res, str) else str(res)
    raise AttributeError(
        f"Unsupported LLM interface. Available attributes: {dir(llm)}"
    )


def _split_paragraphs(text, chunk_chars):
    """Split text into chunks of at most chunk_chars on paragraph boundaries."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks = []
    current = ""

    for para in paragraphs:
        if len(para) > chunk_chars:
            if current:
                chunks.append(current)
                current = ""
            for i in range(0, len(para), chunk_chars):
                chunks.append(para[i : i + chunk_chars])
            continue

        candidate = f"{current}\n\n{para}" if current else para
        if len(candidate) <= chunk_chars:
            current = candidate
        else:
            chunks.append(current)
            current = para

    if current:
        chunks.append(current)

    return chunks


def recursive_answer(llm, question, context, max_depth=2, chunk_chars=1200):
    """Answer a question over a context too large for a single call."""
    # 1. Base case: fits in chunk_chars OR recursion depth is exhausted
    if len(context) <= chunk_chars or max_depth <= 0:
        prompt = (
            "Answer the question using ONLY the context below.\n"
            "If the context does not contain the answer, reply with exactly: NOT FOUND\n\n"
            f"Context:\n{context}\n\n"
            f"Question: {question}"
        )
        return _call_llm(llm, prompt).strip()

    # 2. Split on paragraph boundaries
    chunks = _split_paragraphs(context, chunk_chars)

    if len(chunks) <= 1:
        return recursive_answer(
            llm, question, context, max_depth=0, chunk_chars=chunk_chars
        )

    # 3. Recurse on each chunk with max_depth - 1
    partials = []
    for chunk in chunks:
        ans = recursive_answer(llm, question, chunk, max_depth - 1, chunk_chars)
        if ans and "NOT FOUND" not in ans.upper():
            partials.append(ans)

    if not partials:
        return "I could not find the answer in the provided context."
    if len(partials) == 1:
        return partials[0]

    # 4. Combine the remaining partial answers in one final call
    joined_partials = "\n\n".join(
        f"Part {i + 1}: {p}" for i, p in enumerate(partials)
    )
    combine_prompt = (
        "Using the partial answers below, provide a single concise answer "
        "to the question. Ignore any irrelevant parts.\n\n"
        f"Partial answers:\n{joined_partials}\n\n"
        f"Question: {question}"
    )
    return _call_llm(llm, combine_prompt).strip()
