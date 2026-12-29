DONT_KNOW = "I don't know."

def grounded_answer(llm, question, context):
    if not context:
        return DONT_KNOW

    joined_context = "\n".join(f"- {chunk}" for chunk in context if str(chunk).strip())
    if not joined_context:
        return DONT_KNOW

    prompt = f"""Answer the question using ONLY the facts provided in the context below.
If the context does not contain the answer to the question, respond with the exact string:
{DONT_KNOW}

Do not guess, do not use outside knowledge, and do not add apologies or extra explanation when you do not know.

Context:
{joined_context}

Question: {question}
Answer:"""

    if hasattr(llm, "chat"):
        response = llm.chat(prompt)
    elif hasattr(llm, "complete"):
        response = llm.complete(prompt)
    elif hasattr(llm, "ask"):
        response = llm.ask(prompt)
    elif hasattr(llm, "generate"):
        response = llm.generate(prompt)
    else:
        response = llm(prompt)

    answer = str(response).strip()
    lowered = answer.lower()
    abstention_phrases = (
        "i don't know",
        "i do not know",
        "cannot answer",
        "can't answer",
        "not provided in the context",
        "not mentioned in the context",
        "does not contain",
        "doesn't contain",
        "no information",
    )
    if not answer or any(phrase in lowered for phrase in abstention_phrases):
        return DONT_KNOW

    return answer
