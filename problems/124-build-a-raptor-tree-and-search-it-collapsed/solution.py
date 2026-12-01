def build_tree(chunks, cluster, summarize):
    """Every node of the tree, leaves first, in id order."""
    nodes = [
        {"id": i, "level": 0, "text": chunk, "children": []}
        for i, chunk in enumerate(chunks)
    ]
    layer = list(nodes)
    round_num = 1

    while len(layer) > 1:
        groups = cluster([n["text"] for n in layer])
        if len(groups) >= len(layer):
            break

        next_layer = []
        for group in groups:
            if len(group) == 1:
                next_layer.append(layer[group[0]])
            else:
                members = [layer[idx] for idx in group]
                joined_texts = "\n\n".join(m["text"] for m in members)
                summary_text = summarize(SUMMARY_PROMPT.format(texts=joined_texts)).strip()
                new_node = {
                    "id": len(nodes),
                    "level": round_num,
                    "text": summary_text,
                    "children": [m["id"] for m in members],
                }
                nodes.append(new_node)
                next_layer.append(new_node)

        layer = next_layer
        round_num += 1

    return nodes


def retrieve(nodes, query, budget):
    """Ids of the best nodes at any level, best first, within `budget` tokens."""
    scored = []
    for node in nodes:
        score = similarity(query, node["text"])
        if score > 0:
            scored.append((-score, node["id"], node))

    scored.sort(key=lambda item: (item[0], item[1]))

    selected_ids = []
    used_tokens = 0
    for _, node_id, node in scored:
        tokens = count_tokens(node["text"])
        if used_tokens + tokens > budget:
            break
        used_tokens += tokens
        selected_ids.append(node_id)

    return selected_ids
