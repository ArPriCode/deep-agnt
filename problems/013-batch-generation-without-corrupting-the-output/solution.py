import torch


def generate_batch(prompts, tokenizer, model, max_new_tokens=8):
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    batch = tokenizer(prompts, padding=True, return_tensors="pt")

    with torch.no_grad():
        output = model.generate(
            batch["input_ids"],
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=tokenizer.pad_token_id,
        )

    return [tokenizer.decode(row, skip_special_tokens=True) for row in output]
