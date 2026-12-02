import re


def _key(name):
    cleaned = re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()
    words = [w for w in cleaned.split() if w not in SUFFIXES]
    return " ".join(words)


def merge(extractions):
    entities = {}
    edges = {}

    for item in extractions:
        chunk_id = item["chunk"]

        for ent in item.get("entities", []):
            raw_name = ent["name"].strip()
            k = _key(raw_name)
            if not k:
                continue

            if k not in entities:
                entities[k] = {
                    "name": raw_name,
                    "descriptions": [],
                    "chunks": [],
                }

            desc = ent.get("description", "").strip()
            if desc and desc not in entities[k]["descriptions"]:
                entities[k]["descriptions"].append(desc)

            if chunk_id not in entities[k]["chunks"]:
                entities[k]["chunks"].append(chunk_id)

        for rel in item.get("relationships", []):
            k1 = _key(rel["source"])
            k2 = _key(rel["target"])
            if not k1 or not k2 or k1 == k2:
                continue

            edge = (k1, k2) if k1 < k2 else (k2, k1)
            edges[edge] = edges.get(edge, 0) + 1

    return entities, edges


def global_answer(question, summaries, model, budget):
    mapped_results = []

    for idx, summary in enumerate(summaries):
        reply = model(MAP_PROMPT.format(question=question, summary=summary))
        score, answer = read_map(reply)
        if score > 0 and answer:
            mapped_results.append((-score, idx, answer))

    mapped_results.sort(key=lambda x: (x[0], x[1]))

    packed = []
    used_tokens = 0
    for _, _, answer in mapped_results:
        tokens = count_tokens(answer)
        if used_tokens + tokens <= budget:
            packed.append(answer)
            used_tokens += tokens
        else:
            break

    if not packed:
        return NO_ANSWER

    combined_answers = "\n\n".join(packed)
    final_reply = model(REDUCE_PROMPT.format(question=question, answers=combined_answers))
    return final_reply.strip()
