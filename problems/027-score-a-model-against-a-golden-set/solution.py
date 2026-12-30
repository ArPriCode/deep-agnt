def classify(llm, text):
    prompt = (
        "Classify the sentiment of the following text as exactly one word: "
        "positive, negative, or neutral.\n\n"
        f"Text: {text}\n"
        "Label:"
    )
    response = llm.ask(prompt)
    label = str(response).strip().lower()
    if label in {"positive", "negative", "neutral"}:
        return label
    for candidate in ("positive", "negative", "neutral"):
        if candidate in label:
            return candidate
    return label


def evaluate(llm, cases, classify):
    total = len(cases)
    correct = 0
    failures = []

    for text, expected in cases:
        expected_norm = str(expected).strip().lower()
        try:
            got = classify(llm, text)
            got_norm = str(got).strip().lower()
        except Exception as e:
            failures.append((text, expected, f"ERROR: {e}"))
            continue

        if got_norm == expected_norm:
            correct += 1
        else:
            failures.append((text, expected, got))

    accuracy = round(correct / total, 3) if total > 0 else 0.0
    return {
        "total": total,
        "correct": correct,
        "accuracy": accuracy,
        "failures": failures,
    }
