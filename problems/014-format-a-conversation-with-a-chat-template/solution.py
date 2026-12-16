def format_chat(messages):
    """The prompt string, ready for the assistant to continue."""
    if getattr(tokenizer, "chat_template", None):
        return tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )
    lines = [f"{m['role']}: {m['content']}" for m in messages] + ["assistant:"]
    return "\n".join(lines)


def format_for_training(messages):
    """The full conversation including the assistant's reply."""
    if getattr(tokenizer, "chat_template", None):
        return tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=False,
        )
    lines = [f"{m['role']}: {m['content']}" for m in messages]
    return "\n".join(lines)
