import numpy as np
import torch
import torch.nn.functional as F


def embed(sentences, tokenizer, model):
    """Return normalized sentence embeddings, shape (n, d), as a NumPy array."""
    if not sentences:
        hidden_size = getattr(model.config, "hidden_size", 384)
        return np.empty((0, hidden_size), dtype=np.float32)

    encoded = tokenizer(
        sentences,
        padding=True,
        truncation=True,
        return_tensors="pt",
    )

    device = next(model.parameters()).device
    encoded = {k: v.to(device) for k, v in encoded.items()}

    with torch.no_grad():
        outputs = model(**encoded)
        token_embeddings = outputs.last_hidden_state

    attention_mask = encoded["attention_mask"]
    mask_expanded = (
        attention_mask.unsqueeze(-1).expand(token_embeddings.size()).to(token_embeddings.dtype)
    )

    sum_embeddings = torch.sum(token_embeddings * mask_expanded, dim=1)
    sum_mask = torch.clamp(mask_expanded.sum(dim=1), min=1e-9)
    mean_pooled = sum_embeddings / sum_mask

    normalized = F.normalize(mean_pooled, p=2, dim=1)
    return normalized.cpu().numpy()
