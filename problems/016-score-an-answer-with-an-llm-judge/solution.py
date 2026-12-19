import re

def judge(llm, question, answer):
    prompt = f"""Grade the answer to the question on a scale from 1 to 5.
1: Useless, completely incorrect, or nonsense.
2: Poor, mostly incorrect with major gaps.
3: Mediocre, partially correct but incomplete or flawed.
4: Good, mostly correct and helpful.
5: Excellent, completely accurate and directly answers the question.

Question: {question}
Answer: {answer}

Reply with a single integer from 1 to 5."""

    if callable(llm):
        response = llm(prompt)
    elif hasattr(llm, "chat"):
        response = llm.chat(prompt)
    elif hasattr(llm, "complete"):
        response = llm.complete(prompt)
    elif hasattr(llm, "generate"):
        response = llm.generate(prompt)
    elif hasattr(llm, "ask"):
        response = llm.ask(prompt)
    elif hasattr(llm, "invoke"):
        response = llm.invoke(prompt)
    else:
        raise AttributeError(f"Unknown LLM method. Available: {dir(llm)}")

    match = re.search(r'\d+', str(response))
    if not match:
        return 1
    score = int(match.group())
    return max(1, min(5, score))
