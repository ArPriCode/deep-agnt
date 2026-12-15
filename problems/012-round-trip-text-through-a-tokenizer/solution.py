def count_tokens(text):
    return len(tokenizer.encode(text, add_special_tokens=False))

def roundtrip(text):
    ids = tokenizer.encode(text, add_special_tokens=False)
    return tokenizer.decode(ids, skip_special_tokens=True)

def token_strings(text):
    ids = tokenizer.encode(text, add_special_tokens=False)
    return [tokenizer.decode([token_id]) for token_id in ids]
