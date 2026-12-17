from collections import Counter


def consistent_answer(llm, question, samples=5):
    """Ask `samples` times and return the most common normalised answer."""
    replies = [
        llm.ask(question).strip().lower().removesuffix(".").strip()
        for _ in range(samples)
    ]
    return Counter(replies).most_common(1)[0][0]
